import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from openai import APIConnectionError

from agents.enums import AgentName
from helpers import get_current_user_id
from routes.enums import Response
from routes.schemas import AgentRequest
from schemas import AgentData

logger = logging.getLogger(__name__)

agent_router = APIRouter(prefix="/agent", tags=["agent"])


@agent_router.post("/{agent_name}")
async def ask_agent(request: Request, agent_name: AgentName, agent_request: AgentRequest) -> JSONResponse:
    user_id = await get_current_user_id(request)

    try:
        answer = await request.app.state.agent_controller.ask(
            agent_name, user_id, agent_request.question, agent_request.tz
        )
        answer = AgentData.model_validate(answer)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": Response.AGENT_SUCCESS.value,
                "answer": answer.answer,
            },
        )

    except TimeoutError:
        logger.exception("Agent timed out")
        return JSONResponse(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            content={
                "status": Response.AGENT_TIMEOUT.value,
                "message": "The agent took too long to answer",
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
    