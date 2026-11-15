from datetime import date, datetime, time, timedelta
from typing import NamedTuple
from zoneinfo import ZoneInfo

from agents.enums import MetricGroup, ToolDefault, ToolLimit
from models.enums import AgentMetric, ProgressGroupFormat


class Window(NamedTuple):
    start: date
    end: date
    start_dt: datetime
    end_dt: datetime


def resolve_window(start: date | None, end: date | None, tz: str) -> Window:
    zone = ZoneInfo(tz)
    start = start or ToolDefault.ALL_TIME_START.value
    end = end or datetime.now(zone).date()

    return Window(
        start=start,
        end=end,
        start_dt=datetime.combine(start, time.min, tzinfo=zone),
        end_dt=datetime.combine(end + timedelta(days=1), time.min, tzinfo=zone),
    )


def group_format(metric: AgentMetric, series: bool, window: Window) -> ProgressGroupFormat | None:
    if not series or metric in MetricGroup.SUMMARY_ONLY.value:
        return None

    monthly = metric in MetricGroup.MONTHLY_ONLY.value or (window.end_dt - window.start_dt).days > ToolLimit.MAX_DAILY_DAYS
    return ProgressGroupFormat.MONTH if monthly else ProgressGroupFormat.DAY


async def months_with_games(report_model, user_id, tz: str) -> list[str]:
    window = resolve_window(None, None, tz)
    rows = await report_model.get_progress(
        user_id, AgentMetric.GAMES, window.start_dt, window.end_dt, tz, None, ProgressGroupFormat.MONTH
    )
    return [row["period"] for row in rows][-ToolLimit.MAX_MONTHS_HINT:]
