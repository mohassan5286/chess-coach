import secrets
from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field


class SessionDocument(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    id: str = Field(default_factory=lambda: secrets.token_urlsafe(32), alias="_id")
    user_id: ObjectId
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def get_indexes(cls) -> list[dict]:
        return [
            {
                "key": [("user_id", 1)], 
                "name": "user_id_1", 
                "unique": False
            }
        ]
    