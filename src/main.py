import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_VERBOSITY"] = "error"

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import AsyncMongoClient
from qdrant_client import AsyncQdrantClient

from agents.coach.graph import build_coach
from agents.llm import build_llm
from chess_core import ChessEmbedder
from controllers import (
    CoachController,
    GameReportController,
    GameReviewController,
    MistakeController,
    PracticeController,
    ProfileController,
    ProgressController,
    PuzzleController,
)
from core.config import get_settings
from models import (
    GameReportModel,
    GameReviewModel,
    PuzzleAttemptModel,
    PuzzleModel,
    SessionModel,
    UserModel,
)
from models.puzzle.mistake_model import MistakeModel
from models.puzzle.puzzle_vector_model import PuzzleVectorModel
from routes import (
    auth_router,
    coach_router,
    game_review_router,
    practice_router,
    profile_router,
    progress_router,
    puzzle_router,
)

ALLOWED_ORIGINS = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()

    app.state.db_client = AsyncMongoClient(settings.DATABASE_URL, tz_aware=True)
    app.state.db = app.state.db_client[settings.DATABASE_NAME]
    app.state.qdrant_client = AsyncQdrantClient(url=settings.QDRANT_URL)

    app.state.user_model = await UserModel.create_instance(app.state.db)
    app.state.session_model = await SessionModel.create_instance(app.state.db)
    app.state.game_report_model = await GameReportModel.create_instance(app.state.db)
    app.state.game_review_model = await GameReviewModel.create_instance(app.state.db)
    app.state.mistake_model = await MistakeModel.create_instance(app.state.db)
    app.state.puzzle_model = PuzzleModel(app.state.db)
    app.state.puzzle_attempt_model = await PuzzleAttemptModel.create_instance(app.state.db)
    app.state.puzzle_vector_model = await PuzzleVectorModel.create_instance(app.state.qdrant_client)

    app.state.chess_embedder = ChessEmbedder()

    app.state.game_review_controller = GameReviewController()
    app.state.game_report_controller = GameReportController(app.state.game_review_controller)
    app.state.progress_controller = ProgressController(app.state.game_report_model)
    app.state.profile_controller = ProfileController(app.state.game_report_model, app.state.user_model)
    app.state.mistake_controller = MistakeController(app.state.mistake_model, app.state.game_report_controller)
    app.state.puzzle_controller = PuzzleController(
        app.state.mistake_model,
        app.state.game_report_model,
        app.state.puzzle_model,
        app.state.puzzle_attempt_model,
        app.state.chess_embedder,
        app.state.puzzle_vector_model,
    )
    app.state.practice_controller = PracticeController(
        app.state.puzzle_model,
        app.state.puzzle_attempt_model,
        app.state.game_report_model,
    )
    app.state.coach_controller = CoachController(build_coach(build_llm(), app.state.game_report_model))

    yield

    await app.state.qdrant_client.close()
    await app.state.db_client.close()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(game_review_router)
app.include_router(progress_router)
app.include_router(profile_router)
app.include_router(coach_router)
app.include_router(puzzle_router)
app.include_router(practice_router)
