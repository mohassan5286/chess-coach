from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from models.base_model import BaseModel
from models.db_schemas import PuzzleAttemptDocument
from models.enums import AttemptField, Database, PuzzleSource


class PuzzleAttemptModel(BaseModel):
    def __init__(self, db: object) -> None:
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_PUZZLE_ATTEMPTS.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self) -> None:
        for index in PuzzleAttemptDocument.get_indexes():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def reserve_attempt(self, attempt: PuzzleAttemptDocument) -> bool:
        existing = await self.get_by_puzzle(attempt.user_id, attempt.puzzle_id)
        if existing is not None:
            return existing.solved is None and existing.source == attempt.source
        try:
            await self.collection.insert_one(attempt.model_dump(by_alias=True))
        except DuplicateKeyError:
            return False
        return True

    async def get_puzzle_ids_by_user(self, user_id: ObjectId) -> set[str]:
        query = {AttemptField.USER_ID.value: user_id, AttemptField.SOLVED.value: {"$ne": None}}
        cursor = self.collection.find(query, {AttemptField.PUZZLE_ID.value: 1})
        return {doc[AttemptField.PUZZLE_ID.value] async for doc in cursor}

    async def get_by_puzzle(self, user_id: ObjectId, puzzle_id: str) -> PuzzleAttemptDocument | None:
        doc = await self.collection.find_one({AttemptField.USER_ID.value: user_id, AttemptField.PUZZLE_ID.value: puzzle_id})
        return PuzzleAttemptDocument.model_validate(doc) if doc else None

    async def set_solved(self, user_id: ObjectId, puzzle_id: str, solved: bool) -> bool:
        query = {AttemptField.USER_ID.value: user_id, AttemptField.PUZZLE_ID.value: puzzle_id, AttemptField.SOLVED.value: None}
        outcome = await self.collection.update_one(query, {"$set": {AttemptField.SOLVED.value: solved}})
        return outcome.modified_count == 1

    async def get_mistake_counts(self, user_id: ObjectId) -> dict[ObjectId, int]:
        pipeline = [
            {
                "$match": {
                    AttemptField.USER_ID.value: user_id,
                    AttemptField.SOURCE.value: PuzzleSource.MISTAKE.value,
                    AttemptField.MISTAKE_ID.value: {"$ne": None},
                }
            },
            {"$group": {"_id": f"${AttemptField.MISTAKE_ID.value}", "count": {"$sum": 1}}},
        ]
        cursor = await self.collection.aggregate(pipeline)
        return {row["_id"]: row["count"] async for row in cursor}
    