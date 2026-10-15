from pydantic import BaseModel


class GameReviewRequest(BaseModel):
    pgn: str
    user_color: str = "white"
    