from enum import Enum

from models.enums import AgentMetric


class MetricGroup(Enum):
    SUMMARY_ONLY = frozenset({AgentMetric.OPENINGS, AgentMetric.THEME_COUNTS, AgentMetric.STRENGTH_COUNTS})
    MONTHLY_ONLY = frozenset({AgentMetric.MISTAKES_BY_PHASE})
    