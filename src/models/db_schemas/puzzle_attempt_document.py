from datetime import UTC, datetime

from bson import ObjectId
from pydantic import BaseModel, ConfigDict, Field

from models.enums import AttemptField, PuzzleSource


class PuzzleAttemptDocument(BaseModel):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    mistake_id: ObjectId | None = None
    user_id: ObjectId
    puzzle_id: str
    shown_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    solved: bool | None = None
    source: str = PuzzleSource.MISTAKE.value

    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    @classmethod
    def get_indexes(cls) -> list[dict]:
        key = [(AttemptField.USER_ID.value, 1), (AttemptField.PUZZLE_ID.value, 1)]
        return [
            {
                "key": key, 
                "name": "user_puzzle_unique", 
                "unique": True,
                }
            ]
    