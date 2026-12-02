import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from openai import APIConnectionError

from core.dependency import get_current_user_id
from routes.enums import Response
from routes.schemas import CoachRequest
from schemas import CoachData

logger = logging.getLogger(__name__)

coach_router = APIRouter(prefix="/coach", tags=["coach"])


@coach_router.post("")
async def ask_coach(request: Request, coach_request: CoachRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)

    try:
        data = await request.app.state.coach_controller.ask(
            user_id, coach_request.question, coach_request.tz
        )
        data = CoachData.model_validate(data)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": Response.AGENT_SUCCESS.value,
                "answer": data.answer,
            },
        )

    except TimeoutError:
        logger.exception("Coach timed out")
        return JSONResponse(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            content={
                "status": Response.AGENT_TIMEOUT.value,
                "message": "The coach took too long to answer",
            },
        )

    except APIConnectionError:
        logger.exception("Language model is not reachable")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": Response.AGENT_UNAVAILABLE.value,
                "message": "The language model is not reachable",
            },
        )

    except Exception:
        logger.exception("Failed to answer the question")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": Response.AGENT_FAILED.value,
                "message": "Failed to answer the question",
            },
        )
    