from bson import ObjectId

from models import BaseModel
from models.db_schemas.game_review_document import GameReviewDocument

from .enums import Database


class GameReviewModel(BaseModel):
    def __init__(self, db: object):
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_GAME_REVIEWS.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        for index in GameReviewDocument.get_indexes():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_review(self, review: GameReviewDocument) -> GameReviewDocument:
        await self.collection.insert_one(review.model_dump(by_alias=True))
        return True

    async def delete_by_id(self, review_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": review_id})
        return result.deleted_count == 1

    async def get_by_game_id(self, game_id: ObjectId) -> GameReviewDocument | None:
        document = await self.collection.find_one({"game_id": game_id})
        return GameReviewDocument.model_validate(document) if document else None

    async def get_by_pgn_hash(self, user_id: str, pgn_hash: str) -> GameReviewDocument | None:
        document = await self.collection.find_one({"user_id": user_id, "pgn_hash": pgn_hash})
        return GameReviewDocument.model_validate(document) if document else None

    async def get_by_user(self, user_id: str, limit: int | None = None) -> list[GameReviewDocument]:
        cursor = self.collection.find({"user_id": user_id}).sort("created_at", -1)
        if limit: cursor = cursor.limit(limit)
        documents = await cursor.to_list(length=None)
        return [GameReviewDocument.model_validate(document) for document in documents]
    