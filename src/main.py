from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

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
from helpers import get_settings
from models import GameReportModel, GameReviewModel, SessionModel, UserModel
from routes import (
    agent_router,
    auth_router,
    game_review_router,
    profile_router,
    progress_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()

    app.state.db_client = AsyncMongoClient(settings.DATABASE_URL, tz_aware=True)
    app.state.db = app.state.db_client[settings.DATABASE_NAME]

    app.state.user_model = await UserModel.create_instance(app.state.db)
    app.state.session_model = await SessionModel.create_instance(app.state.db)
    app.state.game_report_model = await GameReportModel.create_instance(app.state.db)
    app.state.game_review_model = await GameReviewModel.create_instance(app.state.db)

    app.state.game_review_controller = GameReviewController()
    app.state.game_report_controller = GameReportController(app.state.game_review_controller)
    app.state.progress_controller = ProgressController(app.state.game_report_model)
    app.state.profile_controller = ProfileController(app.state.game_report_model, app.state.user_model)

    llm = build_llm()
    app.state.agent_controller = AgentController({
        AgentName.COACH: build_coach(llm, app.state.game_report_model),
    })

    yield

    await app.state.db_client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(auth_router)
app.include_router(game_review_router)
app.include_router(progress_router)
app.include_router(profile_router)
app.include_router(agent_router)
