
import csv
import io
import json
import random
import sys
from collections import Counter
from collections.abc import Iterator

import chess
import zstandard
from pymongo import MongoClient
from pymongo.collection import Collection

from helpers import get_settings
from models.enums import Database, Phase, PuzzleField
from scripts.enums import ImportLimit, LichessColumn


TARGET_SIZE = 500_000
MIN_RATING = 400
MAX_RATING = 2800
RATING_BIN_SIZE = 100
RANDOM_SEED = 42

PHASES = {p.value for p in Phase}


def read_rows(path: str) -> Iterator[dict]:
    with open(path, "rb") as file:
        reader = zstandard.ZstdDecompressor().stream_reader(file)
        yield from csv.DictReader(io.TextIOWrapper(reader, encoding="utf-8"))


def get_phase(row: dict) -> str | None:
    themes = row[LichessColumn.THEMES].split()
    return next((theme for theme in themes if theme in PHASES), None)


def is_eligible(row: dict) -> bool:
    rating = int(row[LichessColumn.RATING])

    return (
        MIN_RATING <= rating < MAX_RATING
        and int(row[LichessColumn.POPULARITY]) >= ImportLimit.MIN_POPULARITY
        and int(row[LichessColumn.PLAYS]) >= ImportLimit.MIN_PLAYS
        and int(row[LichessColumn.RATING_DEVIATION]) <= ImportLimit.MAX_RATING_DEVIATION
        and get_phase(row) is not None
    )


def get_rating_bin(rating: int) -> int:
    return (rating // RATING_BIN_SIZE) * RATING_BIN_SIZE


def count_eligible(path: str) -> tuple[dict[int, int], int, int]:
    counts = Counter()
    failed = 0

    for row in read_rows(path):
        try:
            if not is_eligible(row):
                continue

            rating = int(row[LichessColumn.RATING])
            counts[get_rating_bin(rating)] += 1

        except Exception:
            failed += 1

    return dict(counts), sum(counts.values()), failed


def calculate_quotas(
    counts: dict[int, int],
    target_size: int,
) -> dict[int, int]:
    total = sum(counts.values())
    target_size = min(target_size, total)

    quotas = {}
    remainders = []

    for rating_bin, count in counts.items():
        exact_quota = count * target_size / total
        quota = int(exact_quota)

        quotas[rating_bin] = quota
        remainders.append((exact_quota - quota, rating_bin))

    remaining = target_size - sum(quotas.values())

    for _, rating_bin in sorted(remainders, reverse=True)[:remaining]:
        quotas[rating_bin] += 1

    return quotas


def sample_rows(
    path: str,
    quotas: dict[int, int],
) -> dict[int, list[str]]:
    rng = random.Random(RANDOM_SEED)

    reservoirs = {rating_bin: [] for rating_bin in quotas}
    seen = Counter()
    failed = 0

    for row in read_rows(path):
        try:
            if not is_eligible(row):
                continue

            rating = int(row[LichessColumn.RATING])
            rating_bin = get_rating_bin(rating)
            quota = quotas.get(rating_bin, 0)

            if quota == 0:
                continue

            seen[rating_bin] += 1
            reservoir = reservoirs[rating_bin]

            serialized = json.dumps(row, ensure_ascii=False)

            if len(reservoir) < quota:
                reservoir.append(serialized)
            else:
                index = rng.randrange(seen[rating_bin])

                if index < quota:
                    reservoir[index] = serialized

        except Exception:
            failed += 1

    print(f"Sampling pass failed rows: {failed}")

    return reservoirs


def solution(board: chess.Board, ucis: list[str]) -> list[str]:
    board = board.copy()
    line = []

    for uci in ucis:
        move = chess.Move.from_uci(uci)
        line.append(board.san(move))
        board.push(move)

    return line


def to_document(row: dict) -> dict:
    themes = row[LichessColumn.THEMES].split()
    phase = get_phase(row)

    moves = row[LichessColumn.MOVES].split()
    board = chess.Board(row[LichessColumn.FEN])

    board.push_uci(moves[0])

    return {
        PuzzleField.ID.value: row[LichessColumn.PUZZLE_ID],
        PuzzleField.FEN.value: board.fen(),
        PuzzleField.BEST_LINE.value: solution(board, moves[1:]),
        PuzzleField.COLOR.value: chess.COLOR_NAMES[board.turn],
        PuzzleField.PHASE.value: phase,
        PuzzleField.TAGS.value: [theme for theme in themes if theme not in PHASES],
        PuzzleField.RATING.value: int(row[LichessColumn.RATING]),
        PuzzleField.POPULARITY.value: int(row[LichessColumn.POPULARITY]),
        PuzzleField.PLAYS.value: int(row[LichessColumn.PLAYS]),
    }


def flush(collection: Collection, batch: list[dict]) -> int:
    if not batch:
        return 0

    collection.insert_many(batch, ordered=False)
    count = len(batch)
    batch.clear()

    return count


def main(path: str) -> None:
    print("Pass 1/2: counting eligible puzzles...", flush=True)

    rating_counts, total_eligible, count_failed = count_eligible(path)

    if total_eligible == 0:
        print("No eligible puzzles found.")
        return

    target_size = min(TARGET_SIZE, total_eligible)
    quotas = calculate_quotas(rating_counts, target_size)

    print(f"Eligible puzzles: {total_eligible:,}")
    print(f"Target sample: {target_size:,}")
    print(f"Rows failed during counting: {count_failed:,}")

    print("\nRating quotas:")
    for rating_bin in sorted(quotas):
        print(
            f"{rating_bin}-{rating_bin + 99}: "
            f"{quotas[rating_bin]:,} / {rating_counts[rating_bin]:,}"
        )

    print("\nPass 2/2: sampling puzzles...", flush=True)

    reservoirs = sample_rows(path, quotas)

    selected_rows = [
        json.loads(serialized)
        for rating_bin in sorted(reservoirs)
        for serialized in reservoirs[rating_bin]
    ]

    print(f"\nSelected rows: {len(selected_rows):,}")

    settings = get_settings()
    client = MongoClient(settings.DATABASE_URL, tz_aware=True)

    try:
        collection = client[settings.DATABASE_NAME][
            Database.COLLECTION_PUZZLES.value
        ]

        print("\nPreparing MongoDB collection...")
        collection.delete_many({})

        inserted = failed = 0
        batch = []
        selected_ids = set()
        rating_distribution = Counter()
        theme_distribution = Counter()
        phase_distribution = Counter()

        for row in selected_rows:
            try:
                puzzle_id = row[LichessColumn.PUZZLE_ID]

                if puzzle_id in selected_ids:
                    continue

                document = to_document(row)

                selected_ids.add(puzzle_id)
                batch.append(document)

                rating_distribution[
                    get_rating_bin(int(row[LichessColumn.RATING]))
                ] += 1

                phase_distribution[document[PuzzleField.PHASE.value]] += 1

                for theme in document[PuzzleField.TAGS.value]:
                    theme_distribution[theme] += 1

                if len(batch) >= ImportLimit.BATCH_SIZE:
                    inserted += flush(collection, batch)
                    print(f"Inserted: {inserted:,}", flush=True)

            except Exception:
                failed += 1

        inserted += flush(collection, batch)

        print("\nImport completed.")
        print(f"Inserted: {inserted:,}")
        print(f"Failed: {failed:,}")

        print("\nFinal rating distribution:")
        for rating_bin in sorted(rating_distribution):
            print(
                f"{rating_bin}-{rating_bin + 99}: "
                f"{rating_distribution[rating_bin]:,}"
            )

        print("\nPhase distribution:")
        for phase, count in phase_distribution.most_common():
            print(f"{phase}: {count:,}")

        print("\nMost common themes:")
        for theme, count in theme_distribution.most_common(20):
            print(f"{theme}: {count:,}")

    finally:
        client.close()


if __name__ == "__main__":
    main(sys.argv[1])

