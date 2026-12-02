from enum import StrEnum


class ProgressGroupFormat(StrEnum):
    DAY = "%Y-%m-%d"
    MONTH = "%Y-%m"


class ReportField(StrEnum):
    USER_ID = "$user_id"
    CREATED_AT = "$created_at"
    COLOR = "$report_data.color"
    RESULT = "$report_data.result"
    OPENING = "$report_data.opening"
    ACCURACY = "$report_data.accuracy"
    ESTIMATED_ELO = "$report_data.estimated_elo"
    PHASES_ACCURACY = "$report_data.phases_accuracy"
    TOTAL_MOVES = "$report_data.total_moves"
    TOTAL_PHASE_MOVES = "$report_data.total_phase_moves"
    MISSED_MOVE_COUNTS = "$report_data.missed_move_counts"
    STRONG_MOVE_COUNTS = "$report_data.strong_move_counts"
    MISTAKES_BY_PHASE = "$report_data.mistakes_by_phase"
    THEME_COUNTS = "$report_data.theme_counts"
    STRENGTH_COUNTS = "$report_data.strength_counts"

    @property
    def path(self) -> str:
        return self.value.removeprefix("$")


class ReportMetric(StrEnum):
    GAMES = "games"
    ACCURACY = "accuracy"
    ESTIMATED_ELO = "estimated_elo"
    PHASES_ACCURACY = "phases_accuracy"
    RESULTS = "results"
    ERROR_COUNTS = "error_counts"
    STRONG_COUNTS = "strong_counts"
    MISTAKES_BY_PHASE = "mistakes_by_phase"
    THEME_COUNTS = "theme_counts"
    STRENGTH_COUNTS = "strength_counts"
    OPENINGS = "openings"


RECENT_METRICS = frozenset({
    ReportMetric.ACCURACY,
    ReportMetric.ESTIMATED_ELO,
    ReportMetric.PHASES_ACCURACY,
    ReportMetric.OPENINGS,
})
