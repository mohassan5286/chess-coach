from enum import IntEnum, StrEnum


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
    MIN_RATING = 400
    MAX_RATING = 2800
    RATING_BIN_SIZE = 100
    MIN_POPULARITY = 80
    MIN_PLAYS = 100
    MAX_RATING_DEVIATION = 100
    TARGET_SIZE = 500_000
    BATCH_SIZE = 5000
    RANDOM_SEED = 42


class EmbedSetting(IntEnum):
    BATCH_SIZE = 1024
    UPLOAD_CHUNK = 256
    MAX_RETRIES = 5
    RETRY_BASE_SECONDS = 5


class EmbedFile(StrEnum):
    CHECKPOINT = "embed_checkpoint.txt"
    