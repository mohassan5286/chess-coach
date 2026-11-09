from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field

from schemas import GameReviewData


class GameReviewDocument(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    game_id: ObjectId
    user_id: ObjectId
    pgn_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    game_review_data: GameReviewData

    @classmethod
    def get_indexes(cls) -> list[dict]:
        return [
            {
                "key": [("game_id", 1)], 
                "name": "game_id_1", 
                "unique": True
            },
            {
                "key": [("user_id", 1), ("pgn_hash", 1)],
                "name": "user_id_1_pgn_hash_1",
                "unique": True,
            },
            {
                "key": [("user_id", 1), ("created_at", -1)],
                "name": "user_id_1_created_at_-1",
                "unique": False,
            },
        ]
    