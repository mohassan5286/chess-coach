from models import BaseModel
from models.db_schemas.game_report_document import GameReportDocument

from .enums import Database


class GameReportModel(BaseModel):
    def __init__(self, db: object):
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_GAME_REPORT.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        for index in GameReportDocument.get_indexes():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_report(self, report: GameReportDocument) -> GameReportDocument:
        await self.collection.insert_one(report.model_dump(by_alias=True))
        return True

    async def get_by_user(self, user_id: str, limit: int | None = None) -> list[GameReportDocument]:
        cursor = self.collection.find({"user_id": user_id}).sort("created_at", -1)
        if limit: cursor = cursor.limit(limit)
        documents = await cursor.to_list(length=None)
        return [GameReportDocument.model_validate(document) for document in documents]
 