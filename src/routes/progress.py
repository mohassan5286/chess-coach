from fastapi import APIRouter, Request

from helpers.dependency import get_current_user_id
from routes.schemas import MonthProgressRequest, YearProgressRequest
from schemas.progress import MonthProgressResponse, YearProgressResponse

progress_router = APIRouter(prefix="/progress", tags=["progress"])


@progress_router.post("/month", response_model=MonthProgressResponse)
async def get_monthly_progress(
    request: Request,
    progress_request: MonthProgressRequest,
):
    user_id = await get_current_user_id(request)
    controller = request.app.state.progress_controller
    return await controller.get_monthly_progress(str(user_id), progress_request)


@progress_router.post("/year", response_model=YearProgressResponse)
async def get_yearly_progress(
    request: Request,
    progress_request: YearProgressRequest,
):
    user_id = await get_current_user_id(request)
    controller = request.app.state.progress_controller
    return await controller.get_yearly_progress(str(user_id), progress_request)
