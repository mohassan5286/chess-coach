from bson.objectid import ObjectId
from fastapi import HTTPException, Request, status

from helpers import get_settings
from models import SessionModel
from routes.enums import Response


async def get_current_user_id(request: Request) -> ObjectId:
    settings = get_settings()
    session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)

    if session_id:
        session_model = await SessionModel.create_instance(db=request.app.state.db_client)
        user_id = await session_model.get_user_id(session_id, settings.SESSION_IDLE_DAYS)
        if user_id is not None:
            return user_id

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=Response.UNAUTHORIZED.value,
    )
