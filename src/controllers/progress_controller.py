from datetime import datetime
from zoneinfo import ZoneInfo

from models.game_report_model import GameReportModel
from routes.schemas import MonthProgressRequest, YearProgressRequest


class ProgressController:
    def __init__(self, report_model: GameReportModel):
        self.report_model = report_model

    # ---------- public ----------

    async def get_monthly_progress(self, user_id: str, request: MonthProgressRequest) -> dict:
        year, mon = (int(part) for part in request.month.split("-"))
        start, end = self._month_bounds(year, mon, request.tz)

        return {
            "month": f"{year}-{mon:02d}",
            "summary": await self.report_model.get_progress_summary(user_id, start, end, request.tz),
            "days": await self.report_model.get_progress_by_day(user_id, start, end, request.tz),
        }

    async def get_yearly_progress(self, user_id: str, request: YearProgressRequest) -> dict:
        start, end = self._year_bounds(request.year, request.tz)

        return {
            "year": request.year,
            "summary": await self.report_model.get_progress_summary(user_id, start, end, request.tz),
            "months": await self.report_model.get_progress_by_month(user_id, start, end, request.tz),
        }

    # ---------- date ranges ----------

    @staticmethod
    def _month_bounds(year: int, month: int, tz: str) -> tuple[datetime, datetime]:
        zone = ZoneInfo(tz)
        start = datetime(year, month, 1, tzinfo=zone)
        end = datetime(year + (month == 12), month % 12 + 1, 1, tzinfo=zone)
        return start, end

    @staticmethod
    def _year_bounds(year: int, tz: str) -> tuple[datetime, datetime]:
        zone = ZoneInfo(tz)
        return datetime(year, 1, 1, tzinfo=zone), datetime(year + 1, 1, 1, tzinfo=zone)
    