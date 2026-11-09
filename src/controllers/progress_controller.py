from datetime import datetime
from zoneinfo import ZoneInfo

from bson import ObjectId

from controllers.enums import ProgressPeriod
from models.enums import AgentMetric, ProgressGroupFormat
from models.game_report_model import GameReportModel
from routes.schemas import ProgressRequest


class ProgressController:
    def __init__(self, report_model: GameReportModel):
        self.report_model = report_model

    async def get_progress(self, user_id: ObjectId, request: ProgressRequest) -> dict:
        zone = ZoneInfo(request.tz)
        now = datetime.now(zone)
        year = request.year or now.year

        if request.period == ProgressPeriod.MONTH:
            month = request.month or now.month
            start = datetime(year, month, 1, tzinfo=zone)
            end = datetime(year + (month == 12), month % 12 + 1, 1, tzinfo=zone)
            group_format = ProgressGroupFormat.DAY
        else:
            month = None
            start = datetime(year, 1, 1, tzinfo=zone)
            end = datetime(year + 1, 1, 1, tzinfo=zone)
            group_format = ProgressGroupFormat.MONTH

        metric = AgentMetric(request.metric.value)
        points = await self.report_model.get_progress(
            user_id, metric, start, end, request.tz, request.color, group_format
        )

        return {
            "metric": metric.value,
            "period": request.period,
            "year": year,
            "month": month,
            "color": request.color,
            "tz": request.tz,
            "points": points,
        }
    