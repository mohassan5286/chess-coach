from datetime import UTC, datetime, timedelta

from models import BaseModel
from models.db_schemas import SessionDocument

from .enums import Database


class SessionModel(BaseModel):
    def __init__(self, db: object):
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_SESSIONS.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        for index in SessionDocument.get_indexes():
            options = {k: v for k, v in index.items() if k != "key"}
            await self.collection.create_index(index["key"], **options)

    async def create_session(self, user_id) -> SessionDocument:
        session = SessionDocument(user_id=user_id, expires_at=datetime.now(UTC) + timedelta(days=self.settings.SESSION_IDLE_DAYS))
        await self.collection.insert_one(session.model_dump(by_alias=True))
        return session

    async def get_user_id(self, session_id: str, idle_days: int):
        now = datetime.now(UTC)
        record = await self.collection.find_one_and_update(
            {"_id": session_id, "expires_at": {"$gt": now}},
            {"$set": {"expires_at": now + timedelta(days=idle_days)}},
        )
        return record["user_id"] if record else None

    async def delete_session(self, session_id: str):
        await self.collection.delete_one({"_id": session_id})
        