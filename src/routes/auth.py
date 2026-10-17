import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from helpers import get_settings
from models import SessionModel, UserModel
from routes.enums import Response
from routes.schemas import LoginRequest, SignupRequest

logger = logging.getLogger(__name__)

auth_router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()

@auth_router.post("/signup")
async def signup(request: Request, signup_request: SignupRequest):
    try:
        user_model = await UserModel.create_instance(db=request.app.state.db)
        user = await user_model.signup(
            username=signup_request.username,
            password=signup_request.password,
        )
    except Exception as e:
        logger.error(f"Error occurred during signup: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"signal": Response.SIGNUP_FAILED.value},
        )

    if user is None:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"signal": Response.USER_EXISTS.value},
        )

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"signal": Response.SIGNUP_SUCCESS.value},
    )


@auth_router.post("/login")
async def login(request: Request, login_request: LoginRequest):
    try:
        user_model = await UserModel.create_instance(db=request.app.state.db)
        user = await user_model.login(
            username=login_request.username,
            password=login_request.password,
        )

        if user is None:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"signal": Response.LOGIN_FAILED.value},
            )

        session_model = await SessionModel.create_instance(db=request.app.state.db)

        old_session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)
        if old_session_id:
            await session_model.delete_session(old_session_id)

        session = await session_model.create_session(user.id)
    except Exception as e:
        logger.error(f"Error occurred during login: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"signal": Response.LOGIN_FAILED.value},
        )

    response = JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"signal": Response.LOGIN_SUCCESS.value},
    )
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=session.id,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
    )
    return response


@auth_router.post("/logout")
async def logout(request: Request):
    session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)
    if session_id:
        session_model = await SessionModel.create_instance(db=request.app.state.db)
        await session_model.delete_session(session_id)

    response = JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"signal": Response.LOGOUT_SUCCESS.value},
    )
    response.delete_cookie(settings.SESSION_COOKIE_NAME)
    return response
