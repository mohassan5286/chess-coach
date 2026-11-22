from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient
from qdrant_client import AsyncQdrantClient

from agents.coach.graph import build_coach
from agents.enums import AgentName
from agents.llm import build_llm
from controllers import (
    AgentController,
    GameReportController,
    GameReviewController,
    ProfileController,
    ProgressController,
)
from controllers import MistakeController
from controllers import PracticeController
from controllers import PuzzleController
from helpers import get_settings
from helpers.chess_embedder import ChessEmbedder
from models import (
    GameReportModel,
    GameReviewModel,
    PuzzleAttemptModel,
    PuzzleModel,
    SessionModel,
    UserModel,
)
from models.mistake_model import MistakeModel
from models.puzzle_vector_model import PuzzleVectorModel
from routes import (
    agent_router,
    auth_router,
    game_review_router,
    practice_router,
    profile_router,
    progress_router,
    puzzle_router,
)

import logging

logging.basicConfig(level=logging.INFO)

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
        app.state.puzzle_controller,
    )

    llm = build_llm()
    app.state.agent_controller = AgentController({
        AgentName.COACH: build_coach(llm, app.state.game_report_model),
    })

    yield

    await app.state.qdrant_client.close()
    await app.state.db_client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
app.include_router(game_review_router)
app.include_router(progress_router)
app.include_router(profile_router)
app.include_router(agent_router)
app.include_router(puzzle_router)
app.include_router(practice_router)
