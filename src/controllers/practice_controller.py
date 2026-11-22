# controllers/practice_controller.py (new)
from bson import ObjectId

from controllers.enums import (
    FOCUS_THEMES,
    AnswerStatus,
    PracticeFocus,
    PracticeSetting,
    RatingSetting,
)
from controllers.puzzle_controller import PuzzleController
# from models import PuzzleAttemptModel, PuzzleModel
from models.db_schemas import PuzzleAttemptDocument
from models.enums import Phase, PuzzleField
from models.enums.puzzle import PuzzleSource
from schemas import PracticeAnswerData, PracticeData


class PracticeController:
    def __init__(
        self,
        puzzle_model,
        attempt_model,
        puzzle_controller: PuzzleController,
    ) -> None:
        self.puzzle_model = puzzle_model
        self.attempt_model = attempt_model
        self.puzzle_controller = puzzle_controller

    async def next_puzzle(
        self, user_id: ObjectId, focus: PracticeFocus = PracticeFocus.ANY, phase: Phase | None = None
    ) -> PracticeData | None:
        seen_ids = await self.attempt_model.get_puzzle_ids_by_user(user_id)
        elo = await self.puzzle_controller.current_elo(user_id)
        themes = FOCUS_THEMES.get(focus.value)
        for window in (RatingSetting.NARROW, RatingSetting.WIDE):
            puzzles = await self.puzzle_model.get_by_filters(
                elo - window,
                elo + window,
                seen_ids,
                phase.value if phase else None,
                themes,
                PracticeSetting.SAMPLE_SIZE,
            )
            puzzle = await self._serve(user_id, puzzles, focus, phase)
            if puzzle is not None:
                return puzzle
        return None

    async def answer(self, user_id: ObjectId, puzzle_id: str, moves: list[str]) -> PracticeAnswerData | None:
        attempt = await self.attempt_model.get_by_puzzle(user_id, puzzle_id)
        if attempt is None or attempt.solved is not None or attempt.source != PuzzleSource.PRACTICE.value:
            return None
        puzzle = (await self.puzzle_model.get_by_ids([puzzle_id])).get(puzzle_id)
        if puzzle is None:
            return None
        line = self._trim(puzzle[PuzzleField.BEST_LINE.value])
        checked = PuzzleController._check(puzzle[PuzzleField.FEN.value], line, moves)
        if checked is None:
            return None
        status, reply = checked
        if status == AnswerStatus.CONTINUE:
            return PracticeAnswerData(result=status.value, reply=reply)
        solved = status == AnswerStatus.SOLVED
        if not await self.attempt_model.set_solved(user_id, puzzle_id, solved):
            return None
        return PracticeAnswerData(
            result=status.value,
            solution=None if solved else line,
            tags=puzzle[PuzzleField.TAGS.value],
        )

    async def _serve(
        self, user_id: ObjectId, puzzles: list[dict], focus: PracticeFocus, phase: Phase | None
    ) -> PracticeData | None:
        for puzzle in puzzles:
            puzzle_id = puzzle[PuzzleField.ID.value]
            attempt = PuzzleAttemptDocument(user_id=user_id, puzzle_id=puzzle_id, source=PuzzleSource.PRACTICE.value)
            if not await self.attempt_model.create_attempt(attempt):
                continue
            line = self._trim(puzzle[PuzzleField.BEST_LINE.value])
            return PracticeData(
                puzzle_id=puzzle_id,
                fen=puzzle[PuzzleField.FEN.value],
                color=puzzle[PuzzleField.COLOR.value],
                rating=puzzle[PuzzleField.RATING.value],
                moves_to_solve=(len(line) + 1) // 2,
                focus=focus.value,
                phase=phase.value if phase else None,
            )
        return None

    @staticmethod
    def _trim(best_line: list[str]) -> list[str]:
        line = best_line[: PracticeSetting.MAX_PLIES]
        return line if len(line) % 2 else line[:-1]
    