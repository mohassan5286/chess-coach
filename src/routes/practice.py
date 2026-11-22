# routes/practice.py (new)
import logging

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from helpers.dependency import get_current_user_id
from routes.enums import Response
from routes.schemas import PracticeAnswerRequest, PracticeNextRequest

logger = logging.getLogger(__name__)
practice_router = APIRouter(prefix="/practice", tags=["practice"])


@practice_router.post("/next")
async def next_practice(request: Request, body: PracticeNextRequest | None = None) -> JSONResponse:
    user_id = await get_current_user_id(request)
    body = body or PracticeNextRequest()
    controller = request.app.state.practice_controller
    try:
        puzzle = await controller.next_puzzle(user_id, body.focus, body.phase)
    except Exception:
        logger.exception("next_practice failed")
        return JSONResponse(
            status_code=500,
            content={"status": Response.PRACTICE_FAILED.value, "message": "Could not get a puzzle"},
        )
    if puzzle is None:
        return JSONResponse(
            status_code=200,
            content={"status": Response.PRACTICE_NOT_AVAILABLE.value, "message": "No puzzles match your choice"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": Response.PRACTICE_SUCCESS.value, **puzzle.model_dump()},
    )


@practice_router.post("/answer")
async def answer_practice(request: Request, body: PracticeAnswerRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)
    controller = request.app.state.practice_controller
    try:
        answer = await controller.answer(user_id, body.puzzle_id, body.moves)
    except Exception:
        logger.exception("answer_practice failed")
        return JSONResponse(
            status_code=500,
            content={"status": Response.PRACTICE_FAILED.value, "message": "Could not check the answer"},
        )
    if answer is None:
        return JSONResponse(
            status_code=400,
            content={"status": Response.PRACTICE_INVALID.value, "message": "Invalid or already answered puzzle"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": Response.PRACTICE_ANSWERED.value, **answer.model_dump()},
    )
