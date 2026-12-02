from datetime import datetime

from pydantic import BaseModel

from schemas.game_review_data import GameReviewData


class GameHistoryItem(BaseModel):
    created_at: datetime
    review: GameReviewData
    