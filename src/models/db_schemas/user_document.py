from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field


class UserDocument(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    username: str
    username_lower: str
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @classmethod
    def get_indexes(cls) -> list[dict]:
        return [
            {
                "key": [("username_lower", 1)],
                "name": "username_lower_1",
                "unique": True
            }
        ]
    