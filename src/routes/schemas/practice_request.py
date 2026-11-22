from pydantic import BaseModel, ConfigDict, Field

from controllers.enums import PracticeFocus, PracticeSetting
from models.enums import Phase


class PracticeNextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    focus: PracticeFocus = PracticeFocus.ANY
    phase: Phase | None = None


class PracticeAnswerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    puzzle_id: str
    moves: list[str] = Field(min_length=1, max_length=(PracticeSetting.MAX_PLIES.value + 1) // 2)
    