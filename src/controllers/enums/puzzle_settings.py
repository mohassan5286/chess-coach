from enum import IntEnum, StrEnum, Enum

from controllers.enums.tags import MistakeTag


class SeverityWeight(IntEnum):
    MISS = 1
    MISTAKE = 2
    BLUNDER = 3


class ScoreSetting(IntEnum):
    WINDOW_DAYS = 60
    DECAY_DAYS = 30
    MIN_MISTAKES = 3
    MAX_AGE_DAYS = 180


class SearchSetting(IntEnum):
    PAGE_SIZE = 50
    MAX_OFFSET = 500
    MAX_ANCHORS = 5


class RatingSetting(IntEnum):
    NARROW = 150
    WIDE = 300
    DEFAULT_ELO = 1200
    ELO_DAYS = 90


class ServeSetting(IntEnum):
    MAX_PLIES = 3


class PuzzleTag(StrEnum):
    UNTAGGED = "untagged"


class AnswerStatus(StrEnum):
    CONTINUE = "continue"
    SOLVED = "solved"
    FAILED = "failed"


TAG_THEMES: dict[str, list[str]] = {
    MistakeTag.MISSED_FREE_PIECE.value: ["hangingPiece"],
    MistakeTag.MISSED_FORK.value: ["fork"],
    MistakeTag.MISSED_MATE.value: ["mate", "mateIn1", "mateIn2", "mateIn3", "mateIn4", "mateIn5"],
}


class AnchorSetting(IntEnum):
    MAX_PUZZLES = 3


class RerankSetting(Enum):
    SIDE_PENALTY = 0.5
    CAPTURE_FULL = 0.06
    CAPTURE_VICTIM = 0.03
    MATERIAL_PENALTY = 0.03
    MATERIAL_CAP = 10.0
    OVERLAP_BONUS = 0.05
    LOG_TOP = 5


class PieceValue(IntEnum):
    PAWN = 1
    KNIGHT = 3
    BISHOP = 3
    ROOK = 5
    QUEEN = 9
    KING = 0
