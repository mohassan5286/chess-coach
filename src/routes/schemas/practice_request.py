from pydantic import BaseModel, Field

from controllers.enums import PracticeFocus, PracticeSetting
from core.enums import Phase

MAX_MOVES = (PracticeSetting.MAX_PLIES + 1) // 2


class PracticeNextRequest(BaseModel):
    focus: PracticeFocus = PracticeFocus.ANY
    phase: Phase | None = None


class PracticeAnswerRequest(BaseModel):
    puzzle_id: str
    moves: list[str] = Field(min_length=1, max_length=MAX_MOVES)
