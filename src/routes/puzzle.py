import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from core.dependency import get_current_user_id
from routes.enums import Response
from routes.schemas import PuzzleAnswerRequest

logger = logging.getLogger(__name__)

puzzle_router = APIRouter(prefix="/puzzle", tags=["puzzle"])


def _respond(status_code: int, outcome: Response, **content) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"status": outcome.value, **content})


@puzzle_router.post("/next")
async def next_puzzle(request: Request) -> JSONResponse:
    user_id = await get_current_user_id(request)
    try:
        puzzle = await request.app.state.puzzle_controller.next_puzzle(user_id)
    except Exception:
        logger.exception("next_puzzle failed")
        return _respond(status.HTTP_500_INTERNAL_SERVER_ERROR, Response.PUZZLE_FAILED, message="Could not get a puzzle")

    if puzzle is None:
        return _respond(status.HTTP_200_OK, Response.PUZZLE_NOT_AVAILABLE, message="No puzzles available yet")
    return _respond(status.HTTP_200_OK, Response.PUZZLE_SUCCESS, **puzzle.model_dump())


@puzzle_router.post("/answer")
async def answer_puzzle(request: Request, body: PuzzleAnswerRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)
    try:
        answer = await request.app.state.puzzle_controller.answer(user_id, body.puzzle_id, body.moves)
    except Exception:
        logger.exception("answer_puzzle failed")
        return _respond(status.HTTP_500_INTERNAL_SERVER_ERROR, Response.PUZZLE_FAILED, message="Could not check the answer")

    if answer is None:
        return _respond(status.HTTP_400_BAD_REQUEST, Response.PUZZLE_INVALID, message="Invalid or already answered puzzle")
    return _respond(status.HTTP_200_OK, Response.PUZZLE_ANSWERED, **answer.model_dump())
