from fastapi import APIRouter, Request

from helpers.dependency import get_current_user_id
from routes.schemas import ProgressRequest
from schemas import ProgressData

progress_router = APIRouter(prefix="/progress", tags=["progress"])


@progress_router.post("", response_model=ProgressData)
async def get_progress(request: Request, progress_request: ProgressRequest):
    user_id = await get_current_user_id(request)
    controller = request.app.state.progress_controller
    return await controller.get_progress(user_id, progress_request)
