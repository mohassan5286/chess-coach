from enum import IntEnum, StrEnum


class ProfileField(StrEnum):
    GAMES = "games"
    RESULTS = "results"
    ACCURACY = "accuracy"
    ESTIMATED_ELO = "estimated_elo"
    PHASES_ACCURACY = "phases_accuracy"
    OPENINGS = "openings"

class ProfileSetting(IntEnum):
    RECENT_DAYS = 90
    