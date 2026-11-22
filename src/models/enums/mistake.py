from enum import StrEnum


class MistakeField(StrEnum):
    USER_ID = "user_id"
    GAME_ID = "game_id"
    CREATED_AT = "created_at"
    FEN_BEFORE = "fen_before"
    PLAYED = "played"
    BEST_LINE = "best_line"
    KIND = "kind"
    TAGS = "tags"
    PHASE = "phase"


class MistakeKind(StrEnum):
    MISS = "miss"
    MISTAKE = "mistake"
    BLUNDER = "blunder"