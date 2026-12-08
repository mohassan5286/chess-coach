from datetime import datetime

from core.enums import Color, GameResult
from pydantic import BaseModel


class Opening(BaseModel):
    eco: str | None = None
    name: str


class Summary(BaseModel):
    game_accuracy: dict[str, float]
    estimated_elo: dict[str, float]
    phases: dict[str, dict[str, dict[str, float | str] | None]]
    move_classification_counts: dict[str, dict[str, int]]
    opening: Opening
    result: GameResult = "unknown"
    color: Color | None = None


class Move(BaseModel):
    ply: int
    color: str
    san: str
    fen_before: str
    fen_after: str
    top_moves: list[str]
    win_before: float
    win_after: float
    accuracy: float
    classification: str | None


class GameReviewData(BaseModel):
    summary: Summary
    moves: list[Move]


class GameHistoryItem(BaseModel):
    created_at: datetime
    review: GameReviewData
    