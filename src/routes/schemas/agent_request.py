from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {"question": "Am I improving my Elo this month?", "tz": "UTC"}})
    question: str = Field(min_length=1, max_length=500)
    tz: str = "UTC"

    @field_validator("tz")
    @classmethod
    def valid_tz(cls, value: str) -> str:
        ZoneInfo(value)
        return value
    