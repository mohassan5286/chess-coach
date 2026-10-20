from pydantic import BaseModel

from controllers.enums import Color, GameResult, MoveClassification


class ReportSummary(BaseModel):
    user_color: Color
    result: GameResult
    opening: str
    estimated_elo: int
    accuracy: float
    phase_accuracy: dict[str, float]
    total_moves: int = 0


class DidWellMove(BaseModel):
    fen_before: str
    type: MoveClassification


class MissedMove(BaseModel):
    fen_before: str
    type: MoveClassification
    best: str | None
    swing: float


class GameReportData(BaseModel):
    summary: ReportSummary
    did_well: list[DidWellMove]
    missed: list[MissedMove]
