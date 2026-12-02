from pydantic import BaseModel


class CoachData(BaseModel):
    answer: str
    