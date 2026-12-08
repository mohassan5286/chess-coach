import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from core.dependency import get_current_user_id
from routes.enums import Response
from routes.schemas import PracticeAnswerRequest, PracticeNextRequest

logger = logging.getLogger(__name__)

practice_router = APIRouter(prefix="/practice", tags=["practice"])


def _respond(status_code: int, outcome: Response, **content) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"status": outcome.value, **content})


@practice_router.post("/next")
async def next_practice(request: Request, body: PracticeNextRequest | None = None) -> JSONResponse:
    user_id = await get_current_user_id(request)
    body = body or PracticeNextRequest()
    try:
        puzzle = await request.app.state.practice_controller.next_puzzle(user_id, body.focus, body.phase)
    except Exception:
        logger.exception("next_practice failed")
        return _respond(status.HTTP_500_INTERNAL_SERVER_ERROR, Response.PRACTICE_FAILED, message="Could not get a puzzle")

    if puzzle is None:
        return _respond(status.HTTP_200_OK, Response.PRACTICE_NOT_AVAILABLE, message="No puzzles match your choice")
    return _respond(status.HTTP_200_OK, Response.PRACTICE_SUCCESS, **puzzle.model_dump())


@practice_router.post("/answer")
async def answer_practice(request: Request, body: PracticeAnswerRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)
    try:
        answer = await request.app.state.practice_controller.answer(user_id, body.puzzle_id, body.moves)
    except Exception:
        logger.exception("answer_practice failed")
        return _respond(status.HTTP_500_INTERNAL_SERVER_ERROR, Response.PRACTICE_FAILED, message="Could not check the answer")

    if answer is None:
        return _respond(status.HTTP_400_BAD_REQUEST, Response.PRACTICE_INVALID, message="Invalid or already answered puzzle")
    return _respond(status.HTTP_200_OK, Response.PRACTICE_ANSWERED, **answer.model_dump())
