from enum import IntEnum, StrEnum, Enum


class LichessColumn(StrEnum):
    PUZZLE_ID = "PuzzleId"
    FEN = "FEN"
    MOVES = "Moves"
    RATING = "Rating"
    RATING_DEVIATION = "RatingDeviation"
    POPULARITY = "Popularity"
    PLAYS = "NbPlays"
    THEMES = "Themes"


class ImportLimit(IntEnum):
    BATCH_SIZE = 5000
    MIN_POPULARITY = 80
    MIN_PLAYS = 100
    MAX_RATING_DEVIATION = 100


class EmbedSetting(IntEnum):
    BATCH_SIZE = 1024
    UPLOAD_CHUNK = 256
    MAX_RETRIES = 5
    RETRY_BASE_SECONDS = 5


class EmbedFile(Enum):
    CHECKPOINT = "embed_checkpoint.txt"
