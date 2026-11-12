import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from helpers import get_current_user_id
from routes.enums import Response
from schemas import ProfileData

logger = logging.getLogger(__name__)

profile_router = APIRouter(prefix="/profile", tags=["profile"])


@profile_router.get("")
async def get_profile(request: Request) -> JSONResponse:
    user_id = await get_current_user_id(request)

    try:
        profile = await request.app.state.profile_controller.get_profile(user_id)
        profile = ProfileData.model_validate(profile)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": Response.PROFILE_SUCCESS.value,
                "profile": profile.model_dump(mode="json"),
            },
        )

    except Exception:
        logger.exception("Failed to retrieve profile")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": Response.PROFILE_FAILED.value,
                "message": "Failed to retrieve profile",
            },
        )
    