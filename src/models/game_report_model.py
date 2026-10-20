from datetime import datetime

from bson.objectid import ObjectId

from controllers.enums import MoveClassification
from models import BaseModel
from models.db_schemas.game_report_document import GameReportDocument

from .enums import Database
from .enums.progress import ProgressGroupFormat, ReportField


class GameReportModel(BaseModel):
    def __init__(self, db: object):
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_GAME_REPORTS.value]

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

    # ---------- progress ----------

    async def get_progress_by_day(self, user_id: str, start: datetime, end: datetime, tz: str) -> list[dict]:
        return await self._aggregate(user_id, start, end, tz, group_format=ProgressGroupFormat.DAY)

    async def get_progress_by_month(self, user_id: str, start: datetime, end: datetime, tz: str) -> list[dict]:
        return await self._aggregate(user_id, start, end, tz, group_format=ProgressGroupFormat.MONTH)

    async def get_progress_summary(self, user_id: str, start: datetime, end: datetime, tz: str) -> dict | None:
        result = await self._aggregate(user_id, start, end, tz, group_format=None)
        return result[0] if result else None

    @staticmethod
    def _count(array_field: ReportField, kind: MoveClassification) -> dict:
        """Items in did_well / missed whose type == kind (0 if the array is missing)."""
        return {
            "$size": {
                "$filter": {
                    "input": {"$ifNull": [array_field.value, []]},
                    "as": "m",
                    "cond": {"$eq": ["$$m.type", kind.value]},
                }
            }
        }

    async def _aggregate(
        self,
        user_id: str,
        start: datetime,
        end: datetime,
        tz: str,
        group_format: ProgressGroupFormat | None,
    ) -> list[dict]:
        """
        group_format=None   -> one document for the whole range
        group_format=DAY    -> one per day   (user's timezone)
        group_format=MONTH  -> one per month (user's timezone)
        """
        group_id = (
            {"$dateToString": {"format": group_format.value, "date": "$created_at", "timezone": tz}}
            if group_format
            else None
        )
        pipeline = [
            {"$match": {"user_id": ObjectId(user_id), "created_at": {"$gte": start, "$lt": end}}},
            {"$group": {
                "_id": group_id,
                "games": {"$sum": 1},
                "elo": {"$avg": ReportField.ESTIMATED_ELO.value},
                "accuracy": {"$avg": ReportField.ACCURACY.value},
                "opening": {"$avg": ReportField.OPENING_ACCURACY.value},
                "middlegame": {"$avg": ReportField.MIDDLEGAME_ACCURACY.value},
                "endgame": {"$avg": ReportField.ENDGAME_ACCURACY.value},
                # did_well
                "brilliant": {"$sum": self._count(ReportField.DID_WELL, MoveClassification.BRILLIANT)},
                "great": {"$sum": self._count(ReportField.DID_WELL, MoveClassification.GREAT)},
                # missed
                "miss": {"$sum": self._count(ReportField.MISSED, MoveClassification.MISS)},
                "mistakes": {"$sum": self._count(ReportField.MISSED, MoveClassification.MISTAKE)},
                "blunders": {"$sum": self._count(ReportField.MISSED, MoveClassification.BLUNDER)},
            }},
            {"$project": {
                "_id": 0,
                "period": "$_id",
                "games": 1,
                "elo": {"$round": ["$elo", 0]},
                "accuracy": {"$round": ["$accuracy", 1]},
                "opening": {"$round": ["$opening", 1]},
                "middlegame": {"$round": ["$middlegame", 1]},
                "endgame": {"$round": ["$endgame", 1]},
                "brilliant": 1,
                "great": 1,
                "miss": 1,
                "mistakes": 1,
                "blunders": 1,
            }},
            {"$sort": {"period": 1}},
        ]
        cursor = await self.collection.aggregate(pipeline)
        return await cursor.to_list(length=None)
    