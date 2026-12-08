import hashlib
import logging

from bson import ObjectId
from fastapi import APIRouter, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError

from core.dependency import get_current_user_id
from models.db_schemas import GameReportDocument, GameReviewDocument
from routes.enums import Response
from routes.schemas import GameReviewRequest
from schemas import GameHistoryItem, GameReportData, GameReviewData

logger = logging.getLogger(__name__)

game_review_router = APIRouter(prefix="/game_review", tags=["game_review"])


def hash_pgn(pgn: str) -> str:
    return hashlib.sha256(pgn.encode()).hexdigest()


def json_response(status_code: int, code: Response, **content) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"status": code.value, **content},
    )


def review_response(code: Response, review: GameReviewData) -> JSONResponse:
    return json_response(status.HTTP_200_OK, code, review=review.model_dump(mode="json"))


async def generate(state, game_review_request: GameReviewRequest) -> tuple[GameReviewData, GameReportData]:
    pgn = game_review_request.pgn
    user_color = game_review_request.user_color
    review = GameReviewData.model_validate(
        await run_in_threadpool(state.game_review_controller.game_review, pgn, user_color)
    )
    report = GameReportData.model_validate(
        await run_in_threadpool(state.game_report_controller.generate_report, pgn, user_color)
    )
    return review, report


@game_review_router.post("/review")
async def game_review(request: Request, game_review_request: GameReviewRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)

    state = request.app.state
    review_model = state.game_review_model
    report_model = state.game_report_model
    mistake_controller = state.mistake_controller

    pgn_hash = hash_pgn(game_review_request.pgn)

    try:
        existing = await review_model.get_by_pgn_hash(user_id, pgn_hash)
        if existing:
            return review_response(Response.GAME_REVIEW_EXISTS, existing.game_review_data)

        review, report = await generate(state, game_review_request)

        game_id = ObjectId()
        metadata = {"game_id": game_id, "user_id": user_id, "pgn_hash": pgn_hash}

        try:
            await review_model.create_review(GameReviewDocument(**metadata, game_review_data=review))
        except DuplicateKeyError:
            existing = await review_model.get_by_pgn_hash(user_id, pgn_hash)
            return review_response(Response.GAME_REVIEW_EXISTS, existing.game_review_data)

        try:
            await report_model.create_report(GameReportDocument(**metadata, report_data=report))
        except Exception:
            await review_model.delete_by_game_id(game_id)
            raise

        await mistake_controller.create_from_review(
            user_id, game_id, game_review_request.pgn, game_review_request.user_color
        )

        return review_response(Response.GAME_REVIEW_SUCCESS, review)

    except Exception:
        logger.exception("Game review failed")
        return json_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            Response.GAME_REVIEW_FAILED,
            message="Failed to retrieve game history",
        )


@game_review_router.get("/history")
async def game_review_history(request: Request) -> JSONResponse:
    user_id = await get_current_user_id(request)

    try:
        documents = await request.app.state.game_review_model.get_by_user(user_id)

        games = [
            GameHistoryItem(
                created_at=doc.created_at,
                review=doc.game_review_data,
            ).model_dump(mode="json")
            for doc in documents
        ]

        return json_response(
            status.HTTP_200_OK,
            Response.GAME_HISTORY_SUCCESS,
            total=len(games),
            games=games,
        )

    except Exception:
        logger.exception("Game history failed")
        return json_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            Response.GAME_HISTORY_FAILED,
            message="Failed to retrieve game history",
        )
    