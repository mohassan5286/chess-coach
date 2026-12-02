from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from controllers.enums import ProgressLimit, ProgressPeriod
from core.enums import Color
from models.enums import ReportMetric
from routes.schemas.enums import USER_METRICS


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

    metric: ReportMetric
    period: ProgressPeriod = ProgressPeriod.MONTH
    year: int | None = Field(default=None, ge=ProgressLimit.MIN_YEAR, le=ProgressLimit.MAX_YEAR)
    month: int | None = Field(default=None, ge=1, le=12)
    color: Color | None = None
    tz: str = "UTC"

    @field_validator("metric")
    @classmethod
    def validate_metric(cls, value: ReportMetric) -> ReportMetric:
        if value not in USER_METRICS:
            raise ValueError("Metric not available")
        return value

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
    