from models.enums import ReportMetric

USER_METRICS = frozenset({
    ReportMetric.GAMES,
    ReportMetric.ACCURACY,
    ReportMetric.ESTIMATED_ELO,
    ReportMetric.PHASES_ACCURACY,
    ReportMetric.RESULTS,
})
