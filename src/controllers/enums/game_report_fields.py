from enum import Enum


class Color(str, Enum):
    WHITE = "white"
    BLACK = "black"


class MoveClassification(str, Enum):
    BRILLIANT = "brilliant"
    GREAT = "great"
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


class ReportEnum(Enum):
    MAX_DID_WELL = 2
    MAX_MISSED = 5


class GameResult(str, Enum):
    WON = "won"
    LOST = "lost"
    DREW = "drew"
    UNKNOWN = "unknown"


class PGNResult(str, Enum):
    WHITE_WINS = "1-0"
    BLACK_WINS = "0-1"
    DRAW = "1/2-1/2"
    