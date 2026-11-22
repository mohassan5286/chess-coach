from pydantic import BaseModel, ConfigDict, Field

from controllers.enums import ServeSetting


class PuzzleAnswerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    puzzle_id: str
    moves: list[str] = Field(min_length=1, max_length=ServeSetting.MAX_PLIES.value)
