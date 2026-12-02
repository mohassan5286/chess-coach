from models.enums import ReportMetric

COACH_METRICS = frozenset({
    ReportMetric.GAMES,
    ReportMetric.ACCURACY,
    ReportMetric.ESTIMATED_ELO,
    ReportMetric.PHASES_ACCURACY,
    ReportMetric.RESULTS,
    ReportMetric.ERROR_COUNTS,
    ReportMetric.STRONG_COUNTS,
    ReportMetric.MISTAKES_BY_PHASE,
    ReportMetric.THEME_COUNTS,
    ReportMetric.STRENGTH_COUNTS,
    ReportMetric.OPENINGS,
})
