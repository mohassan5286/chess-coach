import json
import logging
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from core.constants import ALL_TIME_START, RECENT_GAMES
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from agents.coach.enums import COACH_METRICS, GroupBy, ToolLimit
from core.enums import Color
from models.enums import RECENT_METRICS, ProgressGroupFormat, ReportMetric

logger = logging.getLogger(__name__)

FORMATS = {GroupBy.DAY: ProgressGroupFormat.DAY, GroupBy.MONTH: ProgressGroupFormat.MONTH}


def build_get_progress(report_model):
    @tool
    async def get_progress(
        metric   : ReportMetric,
        start    : date    | None = None,
        end      : date    | None = None,
        color    : Color   | None = None,
        group_by : GroupBy | None = None,
        config   : RunnableConfig = None,
        ) -> str:
        
        """Get the user's chess stats for one time window.

        `start` and `end` are ISO dates (YYYY-MM-DD), `end` is inclusive. They mean
        the day a game was REVIEWED, not played. Work relative dates out from
        today's date in the system message.

        If both are left out: accuracy, phases_accuracy, estimated_elo and openings
        use the user's most is_summary games (the response says how many), and every
        other metric uses all time.

        `color` filters to white or black games. Leave it out to include both.

        `group_by` is `day` or `month` for a trend (one row per day or month). Use
        `day` for short windows (a few weeks) and `month` for longer ones. Leave it
        out for one aggregate for the window. openings always return one list for
        the whole window. To compare two periods, call this once per period.

        Metrics: games, accuracy, phases_accuracy, estimated_elo, results,
        error_counts, strong_counts, theme_counts, strength_counts,
        mistakes_by_phase, openings.
        """

        if metric not in COACH_METRICS:
            return json.dumps({"error": f"metric not available: {metric.value}"})

        user_id, tz = config["configurable"]["user_id"], config["configurable"]["tz"]
        zone = ZoneInfo(tz)

        start_date = start or ALL_TIME_START.date()
        end_date = end or datetime.now(zone).date()
        start_dt = datetime.combine(start_date, time.min, tzinfo=zone)
        end_dt = datetime.combine(end_date + timedelta(days=1), time.min, tzinfo=zone)

        is_summary = start is None and end is None and metric in RECENT_METRICS

        if group_by is None:
            last_n = RECENT_GAMES if is_summary else None
            rows = await report_model.get_summary(user_id, metric, start_dt, end_dt, color, last_n=last_n)
        else:
            rows = await report_model.get_progress(user_id, metric, start_dt, end_dt, tz, FORMATS[group_by], color)

        logger.info("get_progress metric=%s group_by=%s rows=%d", metric.value, group_by, len(rows))

        result = {
            "metric": metric.value,
            "color": color.value if color else None,
            "start": start_date.isoformat(),
            "end": end_date.isoformat(),
        }
        
        if group_by:
            result["group_by"] = group_by.value
        elif is_summary:
            result["basis"] = f"last {RECENT_GAMES} games"

        if rows:
            result["rows"] = rows[:ToolLimit.MAX_OPENINGS] if metric == ReportMetric.OPENINGS else rows
        else:
            result["note"] = "no games reviewed in this window"

        return json.dumps(result, default=str)

    return get_progress
