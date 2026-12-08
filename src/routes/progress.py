import logging

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse

from core.dependency import get_current_user_id
from routes.enums import Response
from routes.schemas import ProgressRequest
from schemas import ProgressData

logger = logging.getLogger(__name__)

progress_router = APIRouter(prefix="/progress", tags=["progress"])


@progress_router.get("")
async def get_progress(request: Request, progress_request: ProgressRequest = Depends()) -> JSONResponse:
    user_id = await get_current_user_id(request)

    try:
        result = await request.app.state.progress_controller.get_progress(user_id = user_id, request = progress_request)
        progress = ProgressData.model_validate(result).model_dump(mode="json")

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": Response.PROGRESS_SUCCESS.value,
                "progress": progress,
            },
        )

    except Exception:
        logger.exception("Progress failed")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": Response.PROGRESS_FAILED.value,
                "message": "Failed to retrieve progress",
            },
        )