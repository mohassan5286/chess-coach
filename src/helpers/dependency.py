from bson.objectid import ObjectId
from fastapi import HTTPException, Request, status

from helpers import get_settings


async def get_current_user_id(request: Request) -> ObjectId:
    session_id = request.cookies.get(get_settings().SESSION_COOKIE_NAME)

    if session_id:
        user_id = await request.app.state.session_model.get_user_id(session_id)
        if user_id is not None:
            return user_id

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
