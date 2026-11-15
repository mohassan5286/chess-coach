from agents.coach.prompts import SYSTEM_PROMPT
from agents.coach.tools import build_tools
from agents.graph import build_agent


def build_coach(llm, report_model):
    return build_agent(llm, build_tools(report_model), SYSTEM_PROMPT)
