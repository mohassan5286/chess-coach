from pydantic import BaseModel


class ProgressPoint(BaseModel):
    period: str | None = None
    games: int
    elo: int | None = None
    accuracy: float | None = None
    opening: float | None = None
    middlegame: float | None = None
    endgame: float | None = None
    brilliant: int = 0
    great: int = 0
    miss: int = 0
    mistakes: int = 0
    blunders: int = 0


class MonthProgressResponse(BaseModel):
    month: str
    summary: ProgressPoint | None
    days: list[ProgressPoint]


class YearProgressResponse(BaseModel):
    year: int
    summary: ProgressPoint | None
    months: list[ProgressPoint]
    