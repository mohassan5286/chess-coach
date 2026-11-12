from pydantic import BaseModel


class ProfileData(BaseModel):
    username: str
    total_games: int
    wins: int
    draws: int
    losses: int
    accuracy: float | None
    estimated_elo: int | None
    phases_accuracy: dict[str, float | None]
    top_opening: str | None
