import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from langgraph.errors import GraphRecursionError

from agents.enums import AgentName
from controllers.enums import AgentLimit, AgentMessage
from schemas import AgentData


class AgentController:
    def __init__(self, agents: dict[AgentName, object]):
        self.agents = agents

    async def ask(self, agent_name: AgentName, user_id, question: str, tz: str) -> AgentData:
        today = datetime.now(ZoneInfo(tz)).date()
        context = AgentMessage.CONTEXT.format(today=today.isoformat(), weekday=today.strftime("%A"), tz=tz)
        messages = [("system", context), ("user", question)]
        config = {
            "configurable": {"user_id": user_id, "tz": tz},
            "recursion_limit": AgentLimit.RECURSION_LIMIT.value,
        }

        try:
            result = await asyncio.wait_for(
                self.agents[agent_name].ainvoke({"messages": messages}, config),
                AgentLimit.TIMEOUT_SECONDS.value,
            )
        except GraphRecursionError:
            return AgentData(answer=AgentMessage.FALLBACK_ANSWER.value)

        return AgentData(answer=str(result["messages"][-1].content))
    