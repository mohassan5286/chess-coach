import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from bson import ObjectId
from langgraph.errors import GraphRecursionError

from controllers.enums import AgentLimit, AgentMessage
from schemas import CoachData


class CoachController:
    def __init__(self, coach) -> None:
        self.coach = coach

    async def ask(self, user_id: ObjectId, question: str, tz: str) -> CoachData:
        today = datetime.now(ZoneInfo(tz)).date()
        context = AgentMessage.CONTEXT.format(
            today=today.isoformat(),
            weekday=today.strftime("%A"),
            tz=tz,
        )
        messages = [("system", context), ("user", question)]
        config = {
            "configurable": {"user_id": user_id, "tz": tz},
            "recursion_limit": AgentLimit.RECURSION_LIMIT,
        }

        try:
            result = await asyncio.wait_for(
                self.coach.ainvoke({"messages": messages}, config),
                AgentLimit.TIMEOUT_SECONDS,
            )
        except (TimeoutError, GraphRecursionError):
            return CoachData(answer=AgentMessage.FALLBACK_ANSWER)

        return CoachData(answer=str(result["messages"][-1].content))
    