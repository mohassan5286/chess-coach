from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, Field


class UserDocument(BaseModel):
    id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    username: str
    username_lower: str
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Config:
        arbitrary_types_allowed = True

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key": [("username_lower", 1)],
                "name": "username_lower_1",
                "unique": True
            }
        ]
    