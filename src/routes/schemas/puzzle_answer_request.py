from pydantic import BaseModel, Field

from controllers.enums import ServeSetting

MAX_MOVES = (ServeSetting.MAX_PLIES + 1) // 2


class PuzzleAnswerRequest(BaseModel):
    puzzle_id: str
    moves: list[str] = Field(min_length=1, max_length=MAX_MOVES)
