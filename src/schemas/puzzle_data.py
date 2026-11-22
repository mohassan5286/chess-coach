from pydantic import BaseModel


class PuzzleData(BaseModel):
    puzzle_id: str
    fen: str
    color: str
    rating: int
    moves_to_solve: int
    focus_tag: str


class PuzzleAnswerData(BaseModel):
    result: str
    reply: str | None = None
    solution: list[str] | None = None
    tags: list[str] | None = None
    