from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, Field, field_validator


class CoachRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    tz: str = "UTC"

    @field_validator("tz")
    @classmethod
    def validate_tz(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError, OSError) as exc:
            raise ValueError("Invalid timezone") from exc
        return value
    