from pydantic import BaseModel


class PracticeData(BaseModel):
    puzzle_id: str
    fen: str
    color: str
    rating: int
    moves_to_solve: int
    focus: str
    phase: str | None = None


class PracticeAnswerData(BaseModel):
    result: str
    reply: str | None = None
    solution: list[str] | None = None
    tags: list[str] | None = None
    