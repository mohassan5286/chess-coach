from enum import IntEnum, StrEnum


class AgentLimit(IntEnum):
    TIMEOUT_SECONDS = 90
    RECURSION_LIMIT = 12


class AgentMessage(StrEnum):
    FALLBACK_ANSWER = "I couldn't work that out. Try rephrasing the question."
    CONTEXT = "Today is {today} ({weekday}). The user's timezone is {tz}."
    