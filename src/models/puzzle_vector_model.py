import uuid

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchAny,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    Range,
    VectorParams,
)

from models.enums.puzzle import PuzzleField
from models.enums.vector import VectorSetting


class PuzzleVectorModel:
    def __init__(self, client: AsyncQdrantClient) -> None:
        self.client = client
        self.collection = VectorSetting.COLLECTION.value

    @classmethod
    async def create_instance(cls, client: AsyncQdrantClient) -> "PuzzleVectorModel":
        instance = cls(client)
        await instance.init_collection()
        return instance

    async def init_collection(self) -> None:
        if not await self.client.collection_exists(self.collection):
            await self.client.create_collection(
                self.collection,
                vectors_config=VectorParams(size=VectorSetting.SIZE.value, distance=Distance.COSINE),
            )
        indexes = (
            (PuzzleField.PHASE, PayloadSchemaType.KEYWORD),
            (PuzzleField.TAGS, PayloadSchemaType.KEYWORD),
            (PuzzleField.RATING, PayloadSchemaType.INTEGER),
        )
        for field, schema in indexes:
            await self.client.create_payload_index(self.collection, field.value, schema)

    @staticmethod
    def point_id(puzzle_id: str) -> str:
        return str(uuid.uuid5(uuid.NAMESPACE_OID, puzzle_id))

    async def create_many(self, puzzles: list[dict], vectors: list[list[float]]) -> None:
        points = [
            PointStruct(
                id=self.point_id(puzzle[PuzzleField.ID.value]),
                vector=vector,
                payload={
                    PuzzleField.ID.value: puzzle[PuzzleField.ID.value],
                    PuzzleField.PHASE.value: puzzle[PuzzleField.PHASE.value],
                    PuzzleField.RATING.value: puzzle[PuzzleField.RATING.value],
                    PuzzleField.TAGS.value: puzzle[PuzzleField.TAGS.value],
                },
            )
            for puzzle, vector in zip(puzzles, vectors)
        ]
        await self.client.upsert(self.collection, points=points)

    async def get_by_vector(
        self,
        vector: list[float],
        min_rating: int,
        max_rating: int,
        phase: str | None = None,
        limit: int = 50,
        offset: int = 0,
        themes: list[str] | None = None,
    ) -> list[tuple[str, float]]:
        must = [FieldCondition(key=PuzzleField.RATING.value, range=Range(gte=min_rating, lte=max_rating))]
        if phase:
            must.append(FieldCondition(key=PuzzleField.PHASE.value, match=MatchValue(value=phase)))
        if themes:
            must.append(FieldCondition(key=PuzzleField.TAGS.value, match=MatchAny(any=themes)))
        response = await self.client.query_points(
            self.collection, query=vector, query_filter=Filter(must=must), limit=limit, offset=offset
        )
        return [(point.payload[PuzzleField.ID.value], point.score) for point in response.points]
    