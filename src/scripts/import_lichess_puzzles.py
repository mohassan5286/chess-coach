import argparse
import csv
import io
import json
import random
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path

import chess
import zstandard
from pymongo import MongoClient, ReplaceOne
from pymongo.collection import Collection

from core import get_settings
from core.enums import Phase
from models.enums import Database, PuzzleField
from scripts.enums import ImportLimit, LichessColumn

PHASES = {p.value for p in Phase}
CHECKPOINT = Path("data/puzzle_import_checkpoint.txt")


def read_checkpoint() -> str | None:
    return (CHECKPOINT.read_text().strip() or None) if CHECKPOINT.exists() else None


def write_checkpoint(last_id: str) -> None:
    CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
    temp = CHECKPOINT.with_suffix(".tmp")
    temp.write_text(last_id)
    temp.replace(CHECKPOINT)


def read_rows(path: str) -> Iterator[dict]:
    with open(path, "rb") as file:
        reader = zstandard.ZstdDecompressor().stream_reader(file)
        yield from csv.DictReader(io.TextIOWrapper(reader, encoding="utf-8"))


def get_phase(row: dict) -> str | None:
    return next((theme for theme in row[LichessColumn.THEMES].split() if theme in PHASES), None)


def get_rating_bin(rating: int) -> int:
    return rating // ImportLimit.RATING_BIN_SIZE * ImportLimit.RATING_BIN_SIZE


def is_eligible(row: dict) -> bool:
    return (
        ImportLimit.MIN_RATING <= int(row[LichessColumn.RATING]) < ImportLimit.MAX_RATING
        and int(row[LichessColumn.POPULARITY]) >= ImportLimit.MIN_POPULARITY
        and int(row[LichessColumn.PLAYS]) >= ImportLimit.MIN_PLAYS
        and int(row[LichessColumn.RATING_DEVIATION]) <= ImportLimit.MAX_RATING_DEVIATION
        and get_phase(row) is not None
    )


def eligible_rows(path: str) -> Iterator[tuple[dict, int]]:
    for row in read_rows(path):
        try:
            if is_eligible(row):
                yield row, get_rating_bin(int(row[LichessColumn.RATING]))
        except (KeyError, ValueError):
            continue


def calculate_quotas(counts: dict[int, int], target_size: int) -> dict[int, int]:
    total = sum(counts.values())
    target_size = min(target_size, total)
    exact = {rating_bin: count * target_size / total for rating_bin, count in counts.items()}
    quotas = {rating_bin: int(value) for rating_bin, value in exact.items()}

    remaining = target_size - sum(quotas.values())
    by_remainder = sorted(exact, key=lambda rating_bin: exact[rating_bin] - quotas[rating_bin], reverse=True)
    for rating_bin in by_remainder[:remaining]:
        quotas[rating_bin] += 1
    return quotas


def sample_rows(path: str, quotas: dict[int, int]) -> Iterator[dict]:
    rng = random.Random(ImportLimit.RANDOM_SEED)
    reservoirs: dict[int, list[str]] = {rating_bin: [] for rating_bin in quotas}
    seen: Counter = Counter()

    for row, rating_bin in eligible_rows(path):
        quota = quotas.get(rating_bin, 0)
        if quota == 0:
            continue

        seen[rating_bin] += 1
        reservoir = reservoirs[rating_bin]
        serialized = json.dumps(row, ensure_ascii=False)
        if len(reservoir) < quota:
            reservoir.append(serialized)
        elif (index := rng.randrange(seen[rating_bin])) < quota:
            reservoir[index] = serialized

    for rating_bin in sorted(reservoirs):
        for serialized in reservoirs[rating_bin]:
            yield json.loads(serialized)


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
    moves = row[LichessColumn.MOVES].split()
    board = chess.Board(row[LichessColumn.FEN])
    board.push_uci(moves[0])

    return {
        PuzzleField.ID.value: row[LichessColumn.PUZZLE_ID],
        PuzzleField.FEN.value: board.fen(),
        PuzzleField.BEST_LINE.value: solution(board, moves[1:]),
        PuzzleField.COLOR.value: chess.COLOR_NAMES[board.turn],
        PuzzleField.PHASE.value: get_phase(row),
        PuzzleField.TAGS.value: [theme for theme in themes if theme not in PHASES],
        PuzzleField.RATING.value: int(row[LichessColumn.RATING]),
        PuzzleField.POPULARITY.value: int(row[LichessColumn.POPULARITY]),
        PuzzleField.PLAYS.value: int(row[LichessColumn.PLAYS]),
    }


def build_documents(rows: Iterable[dict]) -> list[dict]:
    documents: dict[str, dict] = {}
    for row in rows:
        try:
            document = to_document(row)
        except (KeyError, ValueError):
            continue
        documents.setdefault(document[PuzzleField.ID.value], document)
    return list(documents.values())


def insert_documents(collection: Collection, documents: list[dict], last_id: str | None) -> int:
    if last_id:
        checkpoint_index = next(
            (i for i, document in enumerate(documents)
             if document[PuzzleField.ID.value] == last_id),
            None,
        )
        if checkpoint_index is None:
            raise ValueError(f"Checkpoint puzzle ID not found: {last_id}")
        documents = documents[checkpoint_index + 1:]

    inserted = 0

    for start in range(0, len(documents), ImportLimit.BATCH_SIZE):
        batch = documents[start:start + ImportLimit.BATCH_SIZE]

        operations = [
            ReplaceOne(
                {PuzzleField.ID.value: document[PuzzleField.ID.value]},
                document,
                upsert=True,
            )
            for document in batch
        ]

        collection.bulk_write(operations, ordered=False)
        write_checkpoint(batch[-1][PuzzleField.ID.value])
        inserted += len(batch)
        print(f"Inserted: {inserted:,}")

    return inserted


def main(path: str, reset: bool) -> None:
    if reset:
        CHECKPOINT.unlink(missing_ok=True)

    rating_counts = Counter(rating_bin for _, rating_bin in eligible_rows(path))
    total_eligible = sum(rating_counts.values())
    if total_eligible == 0:
        print("No eligible puzzles found.")
        return

    quotas = calculate_quotas(rating_counts, min(ImportLimit.TARGET_SIZE, total_eligible))
    documents = build_documents(sample_rows(path, quotas))

    settings = get_settings()
    client = MongoClient(settings.DATABASE_URL, tz_aware=True)
    try:
        collection = client[settings.DATABASE_NAME][Database.COLLECTION_PUZZLES.value]
        inserted = insert_documents(collection, documents, read_checkpoint())
    finally:
        client.close()

    print(f"Done. Inserted: {inserted:,}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--reset", action="store_true", help="ignore the checkpoint and start over")
    args = parser.parse_args()

    main(args.path, args.reset)
    