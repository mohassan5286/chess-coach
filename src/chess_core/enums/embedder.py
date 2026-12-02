from enum import IntEnum, StrEnum


class EmbedderSetting(StrEnum):
    REPO_ID = "odestorm1/chesslm"


class Turn(IntEnum):
    WHITE = 0
    BLACK = 1
    