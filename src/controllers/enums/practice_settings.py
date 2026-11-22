from enum import IntEnum, StrEnum


class PracticeSetting(IntEnum):
    MAX_PLIES = 15
    SAMPLE_SIZE = 10


class PracticeFocus(StrEnum):
    ANY = "any"
    TACTICS = "tactics"
    MATING = "mating"
    CALCULATION = "calculation"


FOCUS_THEMES: dict[str, list[str]] = {
    PracticeFocus.TACTICS.value: ["fork", "pin", "skewer", "discoveredAttack", "hangingPiece"],
    PracticeFocus.MATING.value: ["mateIn1", "mateIn2", "mateIn3", "backRankMate"],
    PracticeFocus.CALCULATION.value: ["long", "veryLong", "quietMove"],
}
