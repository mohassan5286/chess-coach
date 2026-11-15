import json
import logging
from datetime import date

from agents.coach.tools.helpers import group_format, months_with_games, resolve_window
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from agents.enums import MetricGroup, ToolLimit
from controllers.enums import Color
from models.enums import AgentMetric

logger = logging.getLogger(__name__)


def build_get_progress(report_model):
    @tool
    async def get_progress(
        metric: AgentMetric,
        start: date | None = None,
        end: date | None = None,
        color: Color | None = None,
        series: bool = False,
        config: RunnableConfig = None,
    ) -> str:
        """Get the user's chess stats for one time window.

        `start` and `end` are ISO dates (YYYY-MM-DD) and `end` is inclusive.
        They mean the day a game was REVIEWED, not played. Leave both out for
        all time. Work relative dates out from today's date in the system message.

        `color` filters to white or black games. Leave it out to include both.

        series=False returns one aggregate for the window.
        series=True returns one row per day (windows up to 31 days) or per month,
        for trends. To compare two periods, call this once per period.

        Metrics: games, accuracy, phases_accuracy, estimated_elo, results,
        error_counts, strong_counts, theme_counts, strength_counts,
        mistakes_by_phase, openings.
        theme_counts, strength_counts and openings always return one summary.
        mistakes_by_phase series are monthly.
        """

        cfg = config["configurable"]
        window = resolve_window(start, end, cfg["tz"])
        grouping = group_format(metric, series, window)

        rows = await report_model.get_progress(
            cfg["user_id"], metric, window.start_dt, window.end_dt, cfg["tz"], color, grouping
        )

        logger.info(
            "get_progress metric=%s color=%s series=%s window=%s..%s rows=%d",
            metric.value, color, series, window.start, window.end, len(rows),
        )

        result = {
            "metric": metric.value,
            "color": color.value if color else None,
            "start": window.start.isoformat(),
            "end": window.end.isoformat(),
        }

        if rows:
            result["rows"] = rows[:ToolLimit.MAX_ROWS] if metric in MetricGroup.SUMMARY_ONLY.value else rows
        else:
            result["note"] = "no games reviewed in this window"
            result["months_with_games"] = await months_with_games(report_model, cfg["user_id"], cfg["tz"])

        return json.dumps(result, default=str)

    return get_progress
