from pydantic import BaseModel


class Summary(BaseModel):
    game_accuracy: dict[str, float]
    estimated_elo: dict[str, float]
    phases: dict[str, dict[str, dict[str, float | str]]]
    move_classification_counts: dict[str, dict[str, int]]
    opening: str


class Moves(BaseModel):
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
    moves: list[Moves]
    