from datetime import date
from enum import Enum, IntEnum


class ToolLimit(IntEnum):
    MAX_DAILY_DAYS = 31
    MAX_ROWS = 10
    MAX_MONTHS_HINT = 24


class ToolDefault(Enum):
    ALL_TIME_START = date(2000, 1, 1)
    