import argparse
import asyncio
import time
from pathlib import Path

from pymongo import AsyncMongoClient
from qdrant_client import AsyncQdrantClient

from helpers import ChessEmbedder, get_settings
from models import PuzzleVectorModel
from models.enums import Database, PuzzleField
from scripts.enums import EmbedFile, EmbedSetting

CHECKPOINT = Path(EmbedFile.CHECKPOINT.value)
PROJECTION = {
    PuzzleField.ID.value: 1,
    PuzzleField.FEN.value: 1,
    PuzzleField.PHASE.value: 1,
    PuzzleField.RATING.value: 1,
    PuzzleField.TAGS.value: 1,
}


def read_checkpoint() -> str | None:
    return (CHECKPOINT.read_text().strip() or None) if CHECKPOINT.exists() else None


def write_checkpoint(last_id: str) -> None:
    temp = CHECKPOINT.with_suffix(".tmp")
    temp.write_text(last_id)
    temp.replace(CHECKPOINT)


def id_query(last_id: str | None) -> dict:
    return {PuzzleField.ID.value: {"$gt": last_id}} if last_id else {}


async def upload_chunk(puzzles: list[dict], vectors: list[list[float]], vector_model: PuzzleVectorModel) -> None:
    for attempt in range(1, EmbedSetting.MAX_RETRIES + 1):
        try:
            await vector_model.create_many(puzzles, vectors)
            return
        except Exception as error:
            if attempt == EmbedSetting.MAX_RETRIES:
                raise
            wait = EmbedSetting.RETRY_BASE_SECONDS * 2 ** (attempt - 1)
            print(f"Upload failed ({error!r}); retry {attempt}/{EmbedSetting.MAX_RETRIES} in {wait}s", flush=True)
            await asyncio.sleep(wait)


async def index_batch(puzzles: list[dict], embedder: ChessEmbedder, vector_model: PuzzleVectorModel) -> None:
    fens = [p[PuzzleField.FEN.value] for p in puzzles]
    vectors = await asyncio.to_thread(embedder.embed, fens)
    if len(vectors) != len(puzzles):
        raise ValueError("Puzzle/vector count mismatch")
    step = EmbedSetting.UPLOAD_CHUNK
    for start in range(0, len(puzzles), step):
        await upload_chunk(puzzles[start:start + step], vectors[start:start + step], vector_model)


async def main(reset: bool) -> None:
    settings = get_settings()
    if reset:
        CHECKPOINT.unlink(missing_ok=True)
    last_id = read_checkpoint()

    db_client = AsyncMongoClient(settings.DATABASE_URL, tz_aware=True)
    qdrant_client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=120)
    try:
        collection = db_client[settings.DATABASE_NAME][Database.COLLECTION_PUZZLES.value]
        vector_model = await PuzzleVectorModel.create_instance(qdrant_client)
        embedder = ChessEmbedder()

        remaining = await collection.count_documents(id_query(last_id))
        print(f"Resuming after: {last_id}" if last_id else "Starting from the beginning", flush=True)
        print(f"Puzzles to index: {remaining}", flush=True)

        done = 0
        started = time.time()
        while True:
            cursor = (
                collection.find(id_query(last_id), PROJECTION)
                .sort(PuzzleField.ID.value, 1)
                .limit(EmbedSetting.BATCH_SIZE)
            )
            batch = await cursor.to_list(length=None)
            if not batch:
                break

            await index_batch(batch, embedder, vector_model)
            last_id = batch[-1][PuzzleField.ID.value]
            write_checkpoint(last_id)

            done += len(batch)
            rate = done / (time.time() - started)
            print(f"{done}/{remaining} ({done / remaining * 100:.2f}%) | {rate:.0f} puzzles/s", flush=True)

        print(f"\nIndexing complete: {done} puzzles", flush=True)
    finally:
        await qdrant_client.close()
        await db_client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="ignore the checkpoint and start over")
    asyncio.run(main(parser.parse_args().reset))
    