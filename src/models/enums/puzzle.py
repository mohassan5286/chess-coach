from enum import Enum


class PuzzleField(Enum):
    ID = "_id"
    FEN = "fen"
    BEST_LINE = "best_line"
    COLOR = "color"
    PHASE = "phase"
    TAGS = "tags"
    RATING = "rating"
    POPULARITY = "popularity"
    PLAYS = "plays"


class PuzzleSource(Enum):
    MISTAKE = "mistake"
    PRACTICE = "practice"


class AttemptField(Enum):
    USER_ID = "user_id"
    MISTAKE_ID = "mistake_id"
    PUZZLE_ID = "puzzle_id"
    SHOWN_AT = "shown_at"
    SOLVED = "solved"
    SOURCE = "source"
    