from enum import Enum, StrEnum


class Color(StrEnum):
    WHITE = "white"
    BLACK = "black"


class Phase(StrEnum):
    OPENING = "opening"
    MIDDLEGAME = "middlegame"
    ENDGAME = "endgame"


class MoveClassification(StrEnum):
    BRILLIANT = "brilliant"
    GREAT = "great"
    BEST = "best"
    EXCELLENT = "excellent"
    GOOD = "good"
    BOOK = "book"
    FORCED = "forced"
    INACCURACY = "inaccuracy"
    MISTAKE = "mistake"
    MISS = "miss"
    BLUNDER = "blunder"

class ClassificationGroup(Enum):
    STRONG = (
        MoveClassification.BRILLIANT,
        MoveClassification.GREAT,
    )
    MISSED = (
        MoveClassification.MISS,
        MoveClassification.MISTAKE,
        MoveClassification.BLUNDER,
    )


class GameResult(StrEnum):
    WON = "won"
    LOST = "lost"
    DREW = "drew"
    UNKNOWN = "unknown"


class PGNResult(StrEnum):
    WHITE_WINS = "1-0"
    BLACK_WINS = "0-1"
    DRAW = "1/2-1/2"


class Default(StrEnum):
    UNKNOWN_OPENING = "Unknown Opening"
