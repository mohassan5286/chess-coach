from pydantic import BaseModel


class AgentData(BaseModel):
    answer: str
    