import secrets
from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, Field


class SessionDocument(BaseModel):
    id: str = Field(default_factory=lambda: secrets.token_urlsafe(32), alias="_id")
    user_id: ObjectId
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    expires_at: datetime

    class Config:
        arbitrary_types_allowed = True

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key": [("expires_at", 1)],
                "name": "expires_at_ttl",
                "unique": False,
                "expireAfterSeconds": 0,
            },
            {
                "key": [("user_id", 1)],
                "name": "user_id_1",
                "unique": False,
            },
        ]
    