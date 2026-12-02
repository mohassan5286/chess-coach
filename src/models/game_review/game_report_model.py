from collections import Counter
from datetime import UTC, datetime, timedelta

from bson import ObjectId

from core.constants import ALL_TIME_START, RECENT_GAMES
from core.enums import ClassificationGroup, Color, Default, GameResult, Phase
from models.base_model import BaseModel
from models.db_schemas import GameReportDocument
from models.enums import Database, ProgressGroupFormat, ReportField, ReportMetric

MISSED = [c.value for c in ClassificationGroup.MISSED.value]
STRONG = [c.value for c in ClassificationGroup.STRONG.value]


def _weighted(name: str, value: str, weight: str) -> dict:
    return {
        f"{name}_sum": {"$sum": {"$multiply": [value, weight]}},
        f"{name}_weight": {"$sum": {"$cond": [{"$isNumber": value}, weight, 0]}},
    }


def _mean(name: str, digits: int) -> dict:
    return {"$cond": [
        {"$gt": [f"${name}_weight", 0]},
        {"$round": [{"$divide": [f"${name}_sum", f"${name}_weight"]}, digits]},
        None,
    ]}


def _results() -> tuple[dict, dict]:
    outcomes = {"wins": GameResult.WON, "draws": GameResult.DREW, "losses": GameResult.LOST}
    group = {
        name: {"$sum": {"$cond": [{"$eq": [ReportField.RESULT.value, result.value]}, 1, 0]}}
        for name, result in outcomes.items()
    }
    return group, {name: 1 for name in outcomes}


def _counts(field: ReportField, keys: list[str]) -> tuple[dict, dict]:
    group = {f"count_{k}": {"$sum": f"{field.value}.{k}"} for k in keys}
    project = {"counts": {k: f"$count_{k}" for k in keys}}
    return group, project


class GameReportModel(BaseModel):
    def __init__(self, db: object) -> None:
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_GAME_REPORTS.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self) -> None:
        for index in GameReportDocument.get_indexes():
            await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_report(self, report: GameReportDocument) -> None:
        await self.collection.insert_one(report.model_dump(by_alias=True))

    async def get_by_user(self, user_id: ObjectId, limit: int = 0) -> list[GameReportDocument]:
        cursor = (
            self.collection.find({ReportField.USER_ID.path: user_id})
            .sort(ReportField.CREATED_AT.path, -1)
            .limit(limit)
        )
        return [GameReportDocument.model_validate(doc) async for doc in cursor]

    async def get_progress(
        self,
        user_id: ObjectId,
        metric: ReportMetric,
        start: datetime,
        end: datetime,
        tz: str,
        group_format: ProgressGroupFormat,
        color: Color | None = None,
        ) -> list[dict]:

        match = {
            ReportField.USER_ID.path: user_id,
            ReportField.CREATED_AT.path: {"$gte": start, "$lt": end},
        }
        if color:
            match[ReportField.COLOR.path] = color.value
        
        period = {
            "$dateToString": {
                "format": group_format.value,
                "date": ReportField.CREATED_AT.value,
                "timezone": tz,
            }
        }

        if metric == ReportMetric.THEME_COUNTS:
            return await self._tags(match, period, ReportField.THEME_COUNTS)
        if metric == ReportMetric.STRENGTH_COUNTS:
            return await self._tags(match, period, ReportField.STRENGTH_COUNTS)
        if metric == ReportMetric.OPENINGS:
            return await self._openings(match)

        group, project = self._metric_stages(metric)
        return await self._run([
            {"$match": match},
            {"$group": {"_id": period, **group}},
            {"$project": {"_id": 0, "period": "$_id", **project}},
            {"$sort": {"period": 1}},
        ])

    async def get_summary(
        self,
        user_id: ObjectId,
        metric: ReportMetric,
        start: datetime,
        end: datetime,
        color: Color | None = None,
        last_n: int | None = None,
        ) -> list[dict]:
        
        match = {
            ReportField.USER_ID.path: user_id,
            ReportField.CREATED_AT.path: {"$gte": start, "$lt": end},
        }
        if color:
            match[ReportField.COLOR.path] = color.value

        limit = [{"$sort": {ReportField.CREATED_AT.path: -1}}, {"$limit": last_n}] if last_n else []

        if metric == ReportMetric.THEME_COUNTS:
            return await self._tags(match, None, ReportField.THEME_COUNTS)
        if metric == ReportMetric.STRENGTH_COUNTS:
            return await self._tags(match, None, ReportField.STRENGTH_COUNTS)
        if metric == ReportMetric.OPENINGS:
            return await self._openings(match, limit)

        group, project = self._metric_stages(metric)
        return await self._run([
            {"$match": match},
            *limit,
            {"$group": {"_id": None, **group}},
            {"$project": {"_id": 0, **project}},
        ])

    async def get_current_elo(self, user_id: ObjectId) -> int | None:
        end = datetime.now(UTC) + timedelta(days=1)
        rows = await self.get_summary(user_id, ReportMetric.ESTIMATED_ELO, ALL_TIME_START, end, last_n=RECENT_GAMES)
        value = rows[0].get("estimated_elo") if rows else None
        return int(value) if value is not None else None

    @staticmethod
    def _metric_stages(metric: ReportMetric) -> tuple[dict, dict]:
        match metric:
            case ReportMetric.GAMES:
                return {"games": {"$sum": 1}}, {"games": 1}
            case ReportMetric.ACCURACY:
                group = _weighted("accuracy", ReportField.ACCURACY.value, ReportField.TOTAL_MOVES.value)
                return group, {"accuracy": _mean("accuracy", 1)}
            case ReportMetric.ESTIMATED_ELO:
                group = _weighted("elo", ReportField.ESTIMATED_ELO.value, ReportField.TOTAL_MOVES.value)
                return group, {"estimated_elo": _mean("elo", 0)}
            case ReportMetric.PHASES_ACCURACY:
                group = {}
                for p in Phase:
                    group |= _weighted(
                        f"phase_{p.value}",
                        f"{ReportField.PHASES_ACCURACY.value}.{p.value}",
                        f"{ReportField.TOTAL_PHASE_MOVES.value}.{p.value}",
                    )
                return group, {"phases_accuracy": {p.value: _mean(f"phase_{p.value}", 1) for p in Phase}}
            case ReportMetric.RESULTS:
                return _results()
            case ReportMetric.ERROR_COUNTS:
                return _counts(ReportField.MISSED_MOVE_COUNTS, MISSED)
            case ReportMetric.STRONG_COUNTS:
                return _counts(ReportField.STRONG_MOVE_COUNTS, STRONG)
            case ReportMetric.MISTAKES_BY_PHASE:
                return _counts(ReportField.MISTAKES_BY_PHASE, [p.value for p in Phase])
        raise ValueError(f"Unsupported metric: {metric}")

    async def _tags(self, match: dict, period: dict | None, field: ReportField) -> list[dict]:
        rows = await self._run([
            {"$match": match},
            {"$group": {
                "_id": period,
                "tags": {"$push": {"$objectToArray": {"$ifNull": [field.value, {}]}}},
            }},
            {"$sort": {"_id": 1}},
        ])
        result = []
        for row in rows:
            counts = Counter()
            for tags in row["tags"]:
                for t in tags:
                    counts[t["k"]] += t["v"]
            result.append({"period": row["_id"], "counts": dict(counts.most_common())})
        return result

    async def _openings(self, match: dict, limit: list[dict] | None = None) -> list[dict]:
        match = {
            **match,
            ReportField.OPENING.path: {
                "$nin": [Default.UNKNOWN_OPENING.value, None]
            },
        }
        results_group, results_project = _results()
        return await self._run([
            {"$match": match},
            *(limit or []),
            {"$group": {
                "_id": ReportField.OPENING.value,
                "games": {"$sum": 1},
                **results_group,
                **_weighted("accuracy", ReportField.ACCURACY.value, ReportField.TOTAL_MOVES.value),
                **_weighted("elo", ReportField.ESTIMATED_ELO.value, ReportField.TOTAL_MOVES.value),
            }},
            {"$sort": {"games": -1, "_id": 1}},
            {"$project": {
                "_id": 0,
                "opening": "$_id",
                **results_project,
                "accuracy": _mean("accuracy", 1),
                "estimated_elo": _mean("elo", 0),
            }},
        ])

    async def _run(self, pipeline: list[dict]) -> list[dict]:
        cursor = await self.collection.aggregate(pipeline)
        return await cursor.to_list(length=None)
    