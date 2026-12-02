from langgraph.prebuilt import create_react_agent

from agents.coach.prompts import SYSTEM_PROMPT
from agents.coach.tools import build_tools


def build_coach(llm, report_model):
    return create_react_agent(llm, build_tools(report_model), prompt=SYSTEM_PROMPT)
