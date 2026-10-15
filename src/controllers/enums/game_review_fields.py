from enum import StrEnum


class GameReviewSummaryKey(StrEnum):
    GAME_ACCURACY = "game_accuracy"
    ESTIMATED_ELO = "estimated_elo"
    PHASES = "phases"
    MOVE_CLASSIFICATION_COUNTS = "move_classification_counts"
    OPENING = "opening"


class GameReviewMoveKey(StrEnum):
    PLY = "ply"
    COLOR = "color"
    SAN = "san"
    FEN_BEFORE = "fen_before"
    FEN_AFTER = "fen_after"
    TOP_MOVES = "top_moves"
    WIN_BEFORE = "win_before"
    WIN_AFTER = "win_after"
    ACCURACY = "accuracy"
    CLASSIFICATION = "classification"
    PHASES = "phases"


class GameReviewSourceKey(StrEnum):
    SUMMARY = "summary"
    MOVES = "moves"
    HEADERS = "headers"
    ACCURACY = "accuracy"
    ESTIMATED_RATING = "estimated_rating"
    PHASES = "phases"
    COUNTS = "counts"
    OPENING = "opening"
    ECO = "ECO"
    BEST_MOVE = "best_move"
    LINE = "line"
    PLY = "ply"
    COLOR = "color"
    SAN = "san"
    FEN_BEFORE = "fen_before"
    FEN_AFTER = "fen_after"
    WIN_BEFORE = "win_before"
    WIN_AFTER = "win_after"
    CLASSIFICATION = "classification"


class GameReviewDefault(StrEnum):
    UNKNOWN_OPENING = "Unknown Opening"
