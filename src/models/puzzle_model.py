from models import BaseModel
from models.enums import Database
from models.enums.puzzle import PuzzleField


class PuzzleModel(BaseModel):
    def __init__(self, db: object) -> None:
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_PUZZLES.value]

    async def get_by_ids(self, puzzle_ids: list[str]) -> dict[str, dict]:
        cursor = self.collection.find({PuzzleField.ID.value: {"$in": puzzle_ids}})
        return {doc[PuzzleField.ID.value]: doc async for doc in cursor}

    async def get_by_filters(
        self,
        min_rating: int,
        max_rating: int,
        exclude_ids: set[str],
        phase: str | None = None,
        themes: list[str] | None = None,
        size: int = 10,
    ) -> list[dict]:
        match: dict = {PuzzleField.RATING.value: {"$gte": min_rating, "$lte": max_rating}}
        if exclude_ids:
            match[PuzzleField.ID.value] = {"$nin": list(exclude_ids)}
        if phase:
            match[PuzzleField.PHASE.value] = phase
        if themes:
            match[PuzzleField.TAGS.value] = {"$in": themes}
        cursor = await self.collection.aggregate([{"$match": match}, {"$sample": {"size": size}}])
        return await cursor.to_list(length=None)
    