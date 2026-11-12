from collections import Counter
from datetime import datetime

from bson import ObjectId

from controllers.enums import ClassificationGroup, Color, GameResult, GameReviewDefault
from models import BaseModel
from models.db_schemas.game_report_document import GameReportDocument

from .enums import AgentMetric, Database, Phase, ProgressGroupFormat, ReportField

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
    async def create_instance(cls, db: object) -> "GameReportModel":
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
        metric: AgentMetric,
        start: datetime,
        end: datetime,
        tz: str,
        color: Color | None = None,
        group_format: ProgressGroupFormat | None = None,
    ) -> list[dict]:
        match = {
            ReportField.USER_ID.path: user_id,
            ReportField.CREATED_AT.path: {"$gte": start, "$lt": end},
        }
        if color:
            match[ReportField.COLOR.path] = color.value
        period = None if group_format is None else {
            "$dateToString": {
                "format": group_format.value,
                "date": ReportField.CREATED_AT.value,
                "timezone": tz,
            }
        }

        if metric == AgentMetric.THEME_COUNTS:
            return await self._tags(match, period, ReportField.THEME_COUNTS)
        if metric == AgentMetric.STRENGTH_COUNTS:
            return await self._tags(match, period, ReportField.STRENGTH_COUNTS)
        if metric == AgentMetric.OPENINGS:
            return await self._openings(match)

        group, project = self._metric_stages(metric)
        return await self._run([
            {"$match": match},
            {"$group": {"_id": period, **group}},
            {"$project": {"_id": 0, "period": "$_id", **project}},
            {"$sort": {"period": 1}},
        ])

    @staticmethod
    def _metric_stages(metric: AgentMetric) -> tuple[dict, dict]:
        match metric:
            case AgentMetric.GAMES:
                return {"games": {"$sum": 1}}, {"games": 1}
            case AgentMetric.ACCURACY:
                group = _weighted("accuracy", ReportField.ACCURACY.value, ReportField.TOTAL_MOVES.value)
                return group, {"accuracy": _mean("accuracy", 1)}
            case AgentMetric.ESTIMATED_ELO:
                group = _weighted("elo", ReportField.ESTIMATED_ELO.value, ReportField.TOTAL_MOVES.value)
                return group, {"estimated_elo": _mean("elo", 0)}
            case AgentMetric.PHASES_ACCURACY:
                group = {}
                for p in Phase:
                    group |= _weighted(
                        f"phase_{p.value}",
                        f"{ReportField.PHASES_ACCURACY.value}.{p.value}",
                        f"{ReportField.TOTAL_PHASE_MOVES.value}.{p.value}",
                    )
                return group, {"phases_accuracy": {p.value: _mean(f"phase_{p.value}", 1) for p in Phase}}
            case AgentMetric.RESULTS:
                return _results()
            case AgentMetric.ERROR_COUNTS:
                return _counts(ReportField.MISSED_MOVE_COUNTS, MISSED)
            case AgentMetric.STRONG_COUNTS:
                return _counts(ReportField.STRONG_MOVE_COUNTS, STRONG)
            case AgentMetric.MISTAKES_BY_PHASE:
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

    async def _openings(self, match: dict) -> list[dict]:
        match = {
            **match,
            ReportField.OPENING.path: {
                "$nin": [GameReviewDefault.UNKNOWN_OPENING.value, None]
            },
        }
        results_group, results_project = _results()
        return await self._run([
            {"$match": match},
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
    