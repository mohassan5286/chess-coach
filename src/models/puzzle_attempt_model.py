from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from models import BaseModel
from models.db_schemas import PuzzleAttemptDocument
from models.enums import AttemptField, Database
from models.enums import PuzzleSource


class PuzzleAttemptModel(BaseModel):
    def __init__(self, db: object) -> None:
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_PUZZLE_ATTEMPTS.value]

    @classmethod
    async def create_instance(cls, db: object) -> "PuzzleAttemptModel":
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self) -> None:
        for index in PuzzleAttemptDocument.get_indexes():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_attempt(self, attempt: PuzzleAttemptDocument) -> bool:
        try:
            await self.collection.insert_one(attempt.model_dump(by_alias=True))
        except DuplicateKeyError:
            return False
        return True

    async def get_puzzle_ids_by_user(self, user_id: ObjectId) -> set[str]:
        cursor = self.collection.find({AttemptField.USER_ID.value: user_id}, {AttemptField.PUZZLE_ID.value: 1})
        return {doc[AttemptField.PUZZLE_ID.value] async for doc in cursor}

    async def get_by_puzzle(self, user_id: ObjectId, puzzle_id: str) -> PuzzleAttemptDocument | None:
        doc = await self.collection.find_one({AttemptField.USER_ID.value: user_id, AttemptField.PUZZLE_ID.value: puzzle_id})
        return PuzzleAttemptDocument.model_validate(doc) if doc else None

    async def update_result(self, user_id: ObjectId, puzzle_id: str, result: str, time_ms: int) -> bool:
        outcome = await self.collection.update_one(
            {AttemptField.USER_ID.value: user_id, AttemptField.PUZZLE_ID.value: puzzle_id, AttemptField.RESULT.value: None},
            {"$set": {AttemptField.RESULT.value: result, AttemptField.TIME_MS.value: time_ms}},
        )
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