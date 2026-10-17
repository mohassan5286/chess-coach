import asyncio

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from pymongo.errors import DuplicateKeyError

from models import BaseModel
from models.db_schemas import UserDocument

from .enums import Database

ph = PasswordHasher()
DUMMY_HASH = ph.hash("dummy-password")


class UserModel(BaseModel):
    def __init__(self, db: object):
        super().__init__(db=db)
        self.collection = self.db[Database.COLLECTION_USERS.value]

    @classmethod
    async def create_instance(cls, db: object):
        instance = cls(db=db)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        for index in UserDocument.get_indexes():
            await self.collection.create_index(
                index["key"], name=index["name"], unique=index["unique"]
            )

    async def signup(self, username: str, password: str):
        password_hash = await asyncio.to_thread(ph.hash, password)
        user = UserDocument(
            username=username,
            username_lower=username.lower(),
            password_hash=password_hash,
        )

        try:
            await self.collection.insert_one(user.model_dump(by_alias=True))
        except DuplicateKeyError:
            return None

        return user

    async def login(self, username: str, password: str):
        record = await self.collection.find_one({"username_lower": username.lower()})
        stored_hash = record["password_hash"] if record else DUMMY_HASH

        try:
            await asyncio.to_thread(ph.verify, stored_hash, password)
        except (VerifyMismatchError, InvalidHashError):
            return None

        return UserDocument(**record) if record else None
    