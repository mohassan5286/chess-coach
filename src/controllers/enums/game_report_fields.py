from enum import StrEnum


class GameReportKey(StrEnum):
    COLOR = "color"
    RESULT = "result"
    OPENING = "opening"
    ACCURACY = "accuracy"
    ESTIMATED_ELO = "estimated_elo"
    PHASES_ACCURACY = "phases_accuracy"
    TOTAL_MOVES = "total_moves"
    TOTAL_PHASE_MOVES = "total_phase_moves"
    MISSED_MOVE_COUNTS = "missed_move_counts"
    STRONG_MOVE_COUNTS = "strong_move_counts"
    MISTAKES_BY_PHASE = "mistakes_by_phase"
    THEME_COUNTS = "theme_counts"
    STRENGTH_COUNTS = "strength_counts"
    