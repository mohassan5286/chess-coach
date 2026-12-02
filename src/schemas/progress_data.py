from typing import Any

from pydantic import BaseModel

from controllers.enums import ProgressPeriod
from core.enums import Color


class ProgressData(BaseModel):
    metric: str
    period: ProgressPeriod
    year: int
    month: int | None
    color: Color | None
    tz: str
    points: list[dict[str, Any]]
    