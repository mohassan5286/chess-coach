from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from controllers.enums import Color, ProgressPeriod
from models.enums import ProgressMetric

MIN_YEAR, MAX_YEAR = 2000, 2100


class ProgressRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "metric": "accuracy",
                "period": "month",
                "year": 2026,
                "month": 11,
                "color": "white",
                "tz": "Africa/Cairo",
            }
        },
    )

    metric: ProgressMetric
    period: ProgressPeriod = ProgressPeriod.MONTH
    year: int | None = Field(default=None, ge=MIN_YEAR, le=MAX_YEAR)
    month: int | None = Field(default=None, ge=1, le=12)
    color: Color | None = None
    tz: str = "UTC"

    @field_validator("tz")
    @classmethod
    def validate_tz(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError, OSError):
            raise ValueError("Invalid timezone")
        return value

    @model_validator(mode="after")
    def validate_month(self) -> "ProgressRequest":
        if self.month is not None and self.period != ProgressPeriod.MONTH:
            raise ValueError("month is only valid with period=month")
        return self
    