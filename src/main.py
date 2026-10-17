from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from helpers import get_settings
from routes import auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    
    app.state.db_client = AsyncMongoClient(settings.DATABASE_URL)
    app.state.db = app.state.db_client[settings.DATABASE_NAME]

    yield

    await app.state.db_client.close()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
