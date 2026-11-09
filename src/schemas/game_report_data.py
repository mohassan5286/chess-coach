from pydantic import BaseModel

from controllers.enums import Color, GameResult

Counts = dict[str, int]


class GameReportData(BaseModel):
    color: Color
    opening: str
    result: GameResult
    accuracy: float
    estimated_elo: int
    phases_accuracy: dict[str, float]
    total_moves: int
    total_phase_moves: Counts
    missed_move_counts: Counts
    strong_move_counts: Counts
    mistakes_by_phase: Counts
    theme_counts: Counts
    strength_counts: Counts
    