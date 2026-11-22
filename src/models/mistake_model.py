from datetime import datetime

from bson import ObjectId

from models import BaseModel
from models.db_schemas.mistake_document import MistakeDocument
from models.enums import Database
from models.enums.mistake import MistakeField


class MistakeModel(BaseModel):
    def __init__(self, db: object):
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_MISTAKES.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        for index in MistakeDocument.get_indexes():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_many(self, mistakes: list[MistakeDocument]) -> int:
        if not mistakes:
            return 0
        result = await self.collection.insert_many([m.model_dump(by_alias=True) for m in mistakes])
        return len(result.inserted_ids)

    async def get_since(self, user_id: ObjectId, since: datetime | None = None) -> list[MistakeDocument]:
        query = {MistakeField.USER_ID.value: user_id}
        if since:
            query[MistakeField.CREATED_AT.value] = {"$gte": since}
        cursor = self.collection.find(query).sort(MistakeField.CREATED_AT.value, -1)
        return [MistakeDocument.model_validate(doc) async for doc in cursor]
    