from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from bson import ObjectId

from controllers.enums import ProgressPeriod
from models.enums import ProgressGroupFormat, ReportMetric
from routes.schemas import ProgressRequest

if TYPE_CHECKING:
    from models.game_review import GameReportModel


class ProgressController:
    def __init__(self, report_model: GameReportModel) -> None:
        self.report_model = report_model

    async def get_progress(self, user_id: ObjectId, request: ProgressRequest) -> dict:
        zone = ZoneInfo(request.tz)
        now  = datetime.now(zone)
        year = request.year or now.year

        if request.period == ProgressPeriod.MONTH:
            month = request.month or now.month
            start, end = self._month_range(year, month, zone)
            group_format = ProgressGroupFormat.DAY
        else:
            month = None
            start = datetime(year, 1, 1, tzinfo=zone)
            end = datetime(year + 1, 1, 1, tzinfo=zone)
            group_format = ProgressGroupFormat.MONTH

        metric = ReportMetric(request.metric.value)
        points = await self.report_model.get_progress(user_id, metric, start, end, request.tz, group_format, request.color)

        return {
            "metric": metric.value,
            "period": request.period,
            "year": year,
            "month": month,
            "color": request.color,
            "tz": request.tz,
            "points": points,
        }

    @staticmethod
    def _month_range(year: int, month: int, zone: ZoneInfo) -> tuple[datetime, datetime]:
        start = datetime(year, month, 1, tzinfo=zone)
        if month == 12:
            end = datetime(year + 1, 1, 1, tzinfo=zone)
        else:
            end = datetime(year, month + 1, 1, tzinfo=zone)
        return start, end
    