import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from helpers import get_settings
from routes.enums import Response
from routes.schemas import LoginRequest, SignupRequest

logger = logging.getLogger(__name__)

auth_router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


def signal_response(status_code: int, signal: Response) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"signal": signal.value})


@auth_router.post("/signup")
async def signup(request: Request, signup_request: SignupRequest) -> JSONResponse:
    try:
        user = await request.app.state.user_model.signup(
            username=signup_request.username,
            password=signup_request.password,
        )
    except Exception:
        logger.exception("Signup failed")
        return signal_response(status.HTTP_500_INTERNAL_SERVER_ERROR, Response.SIGNUP_FAILED)

    if user is None:
        return signal_response(status.HTTP_409_CONFLICT, Response.USER_EXISTS)

    return signal_response(status.HTTP_201_CREATED, Response.SIGNUP_SUCCESS)


@auth_router.post("/login")
async def login(request: Request, login_request: LoginRequest) -> JSONResponse:
    state = request.app.state

    try:
        user = await state.user_model.login(
            username=login_request.username,
            password=login_request.password,
        )
        if user is None:
            return signal_response(status.HTTP_401_UNAUTHORIZED, Response.LOGIN_FAILED)

        old_session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)
        if old_session_id:
            await state.session_model.delete_session(old_session_id)

        session = await state.session_model.create_session(user.id)
    except Exception:
        logger.exception("Login failed")
        return signal_response(status.HTTP_500_INTERNAL_SERVER_ERROR, Response.LOGIN_FAILED)

    response = signal_response(status.HTTP_200_OK, Response.LOGIN_SUCCESS)
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=session.id,
        max_age=settings.COOKIE_MAX_AGE,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
    )
    return response


@auth_router.post("/logout")
async def logout(request: Request) -> JSONResponse:
    session_id = request.cookies.get(settings.SESSION_COOKIE_NAME)
    if session_id:
        await request.app.state.session_model.delete_session(session_id)

    response = signal_response(status.HTTP_200_OK, Response.LOGOUT_SUCCESS)
    response.delete_cookie(
        key=settings.SESSION_COOKIE_NAME,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
    )
    return response
