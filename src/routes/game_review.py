import hashlib
import logging

from bson import ObjectId
from fastapi import APIRouter, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError

from helpers.dependency import get_current_user_id
from models.db_schemas import GameReportDocument, GameReviewDocument
from routes.enums import Response
from routes.schemas import GameReviewRequest
from schemas import GameReportData, GameReviewData

logger = logging.getLogger(__name__)

game_review_router = APIRouter()


def hash_pgn(pgn: str) -> str:
    return hashlib.sha256(pgn.encode()).hexdigest()


def review_response(code: Response, review: GameReviewData) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": code.value, "review": review.model_dump(mode="json")},
    )


@game_review_router.post("/game_review")
async def game_review(request: Request, game_review_request: GameReviewRequest):
    # outside the try block, so a missing/invalid session returns 401, not 500
    user_id = await get_current_user_id(request)

    state = request.app.state
    review_model = state.game_review_model
    report_model = state.game_report_model
    pgn_hash = hash_pgn(game_review_request.pgn)

    try:
        existing = await review_model.get_by_pgn_hash(user_id, pgn_hash)
        if existing:
            return review_response(Response.GAME_REVIEW_EXISTS, existing.game_review_data)

        review = GameReviewData.model_validate(
            await run_in_threadpool(state.game_review_controller.game_review, game_review_request.pgn)
        )
        report = GameReportData.model_validate(
            state.game_report_controller.generate_report(game_review_request.pgn, game_review_request.user_color)
        )

        game_id = ObjectId()
        doc_metadata = {"game_id": game_id, "user_id": user_id, "pgn_hash": pgn_hash}

        try:
            await review_model.create_review(
                GameReviewDocument(**doc_metadata, game_review_data=review)
            )
        except DuplicateKeyError:
            existing = await review_model.get_by_pgn_hash(user_id, pgn_hash)
            return review_response(Response.GAME_REVIEW_EXISTS, existing.game_review_data)

        try:
            await report_model.create_report(
                GameReportDocument(**doc_metadata, report_data=report)
            )
        except Exception:
            await review_model.delete_by_game_id(game_id)
            raise

        return review_response(Response.GAME_REVIEW_SUCCESS, review)

    except Exception:
        logger.exception("Game review failed (user_id=%s, pgn_hash=%s)", user_id, pgn_hash)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": Response.GAME_REVIEW_FAILED.value,
                "message": "Failed to generate game review.",
            },
        )
    