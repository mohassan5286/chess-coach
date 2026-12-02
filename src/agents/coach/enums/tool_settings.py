from enum import IntEnum, StrEnum


class GroupBy(StrEnum):
    DAY = "day"
    MONTH = "month"


class ToolLimit(IntEnum):
    MAX_OPENINGS = 10
