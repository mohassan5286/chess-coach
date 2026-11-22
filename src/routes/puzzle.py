import logging

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from helpers.dependency import get_current_user_id
from routes.enums import Response
from routes.schemas import PuzzleAnswerRequest

logger = logging.getLogger(__name__)
puzzle_router = APIRouter(prefix="/puzzle", tags=["puzzle"])


@puzzle_router.post("/next")
async def next_puzzle(request: Request) -> JSONResponse:
    user_id = await get_current_user_id(request)
    controller = request.app.state.puzzle_controller
    try:
        puzzle = await controller.next_puzzle(user_id)
    except Exception:
        logger.exception("next_puzzle failed")
        return JSONResponse(
            status_code=500,
            content={"status": Response.PUZZLE_FAILED.value, "message": "Could not get a puzzle"},
        )
    if puzzle is None:
        return JSONResponse(
            status_code=200,
            content={"status": Response.PUZZLE_NOT_AVAILABLE.value, "message": "No puzzles available yet"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": Response.PUZZLE_SUCCESS.value, **puzzle.model_dump()},
    )


@puzzle_router.post("/answer")
async def answer_puzzle(request: Request, body: PuzzleAnswerRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)
    controller = request.app.state.puzzle_controller
    try:
        answer = await controller.answer(user_id, body.puzzle_id, body.moves)
    except Exception:
        logger.exception("answer_puzzle failed")
        return JSONResponse(
            status_code=500,
            content={"status": Response.PUZZLE_FAILED.value, "message": "Could not check the answer"},
        )
    if answer is None:
        return JSONResponse(
            status_code=400,
            content={"status": Response.PUZZLE_INVALID.value, "message": "Invalid or already answered puzzle"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": Response.PUZZLE_ANSWERED.value, **answer.model_dump()},
    )