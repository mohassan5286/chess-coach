from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, field_validator

MIN_YEAR, MAX_YEAR = 2000, 2100


def _check_timezone(tz: str) -> str:
    try:
        ZoneInfo(tz)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Invalid timezone")
    return tz


class MonthProgressRequest(BaseModel):
    month: str  # YYYY-MM
    tz: str = "UTC"

    @field_validator("month")
    @classmethod
    def validate_month(cls, value: str) -> str:
        try:
            year, month = (int(part) for part in value.split("-"))
        except ValueError:
            raise ValueError("month must be in YYYY-MM format")
        if not 1 <= month <= 12 or not MIN_YEAR <= year <= MAX_YEAR:
            raise ValueError(f"month must be between {MIN_YEAR}-01 and {MAX_YEAR}-12")
        return value

    @field_validator("tz")
    @classmethod
    def validate_tz(cls, value: str) -> str:
        return _check_timezone(value)


class YearProgressRequest(BaseModel):
    year: int
    tz: str = "UTC"

    @field_validator("year")
    @classmethod
    def validate_year(cls, value: int) -> int:
        if not MIN_YEAR <= value <= MAX_YEAR:
            raise ValueError(f"year must be between {MIN_YEAR} and {MAX_YEAR}")
        return value

    @field_validator("tz")
    @classmethod
    def validate_tz(cls, value: str) -> str:
        return _check_timezone(value)
    