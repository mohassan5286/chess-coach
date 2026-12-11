import argparse
import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

from core import get_settings
from chess_core import ChessEmbedder
from pymongo import AsyncMongoClient
from pymongo.asynchronous.collection import AsyncCollection
from qdrant_client import AsyncQdrantClient

import controllers  # noqa: F401  (forces the safe import order, must stay before models)
from models import PuzzleVectorModel
from models.enums import Database, PuzzleField
from scripts.enums import EmbedFile, EmbedSetting

CHECKPOINT = Path(EmbedFile.CHECKPOINT)
INDEXED_FIELDS = (PuzzleField.ID, PuzzleField.FEN, PuzzleField.PHASE, PuzzleField.RATING, PuzzleField.TAGS)
PROJECTION = {field.value: 1 for field in INDEXED_FIELDS}


def read_checkpoint() -> str | None:
    return (CHECKPOINT.read_text().strip() or None) if CHECKPOINT.exists() else None


def write_checkpoint(last_id: str) -> None:
    temp = CHECKPOINT.with_suffix(".tmp")
    temp.write_text(last_id)
    temp.replace(CHECKPOINT)


async def read_batches(collection: AsyncCollection, last_id: str | None) -> AsyncIterator[list[dict]]:
    while True:
        query = {PuzzleField.ID.value: {"$gt": last_id}} if last_id else {}
        cursor = collection.find(query, PROJECTION).sort(PuzzleField.ID.value, 1).limit(EmbedSetting.BATCH_SIZE)
        batch = await cursor.to_list(length=None)
        if not batch:
            return
        yield batch
        last_id = batch[-1][PuzzleField.ID.value]


async def upload_chunk(vector_model: PuzzleVectorModel, puzzles: list[dict], vectors: list[list[float]]) -> None:
    for attempt in range(1, EmbedSetting.MAX_RETRIES + 1):
        try:
            await vector_model.create_many(puzzles, vectors)
            return
        except Exception:
            if attempt == EmbedSetting.MAX_RETRIES:
                raise
            await asyncio.sleep(EmbedSetting.RETRY_BASE_SECONDS * 2 ** (attempt - 1))


async def index_batch(embedder: ChessEmbedder, vector_model: PuzzleVectorModel, puzzles: list[dict]) -> None:
    fens = [puzzle[PuzzleField.FEN.value] for puzzle in puzzles]
    vectors = await asyncio.to_thread(embedder.embed, fens)
    step = EmbedSetting.UPLOAD_CHUNK
    for start in range(0, len(puzzles), step):
        await upload_chunk(vector_model, puzzles[start : start + step], vectors[start : start + step])


async def main(reset: bool) -> None:
    settings = get_settings()
    if reset:
        CHECKPOINT.unlink(missing_ok=True)

    db_client = AsyncMongoClient(settings.DATABASE_URL, tz_aware=True)
    qdrant_client = AsyncQdrantClient(url=settings.QDRANT_URL, timeout=120)
    try:
        collection = db_client[settings.DATABASE_NAME][Database.COLLECTION_PUZZLES.value]
        vector_model = await PuzzleVectorModel.create_instance(qdrant_client)
        embedder = ChessEmbedder()

        indexed = 0
        async for batch in read_batches(collection, read_checkpoint()):
            await index_batch(embedder, vector_model, batch)
            write_checkpoint(batch[-1][PuzzleField.ID.value])
            indexed += len(batch)
            print(f"Indexed so far: {indexed:,}", flush=True)
        print(f"Indexed: {indexed:,}")
    finally:
        await qdrant_client.close()
        await db_client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="ignore the checkpoint and start over")
    asyncio.run(main(parser.parse_args().reset))
    
