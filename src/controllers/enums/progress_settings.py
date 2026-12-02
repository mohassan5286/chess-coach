from enum import IntEnum, StrEnum


class ProgressPeriod(StrEnum):
    MONTH = "month"
    YEAR = "year"


class ProgressLimit(IntEnum):
    MIN_YEAR = 2000
    MAX_YEAR = 2100
