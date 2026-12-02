from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field

from core.enums import Phase
from models.enums import MistakeField, MistakeKind


class MistakeDocument(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, use_enum_values=True)

    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    user_id: ObjectId
    game_id: ObjectId
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    fen_before: str
    played: str
    best_line: list[str]
    kind: MistakeKind
    tags: list[str]
    phase: Phase

    @classmethod
    def get_indexes(cls) -> list[dict]:
        return [
            {
                "key": [(MistakeField.USER_ID.value, 1), (MistakeField.CREATED_AT.value, -1)],
                "name": "user_id_1_created_at_-1",
                "unique": False,
            },
        ]
    