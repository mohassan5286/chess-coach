from bson import ObjectId

from controllers.enums import (
    FOCUS_THEMES,
    AnswerStatus,
    PracticeFocus,
    PracticeSetting,
    RatingSetting,
)
from controllers.puzzle.answer_checker import check_answer
from core.enums import Phase
from models import GameReportModel, PuzzleAttemptModel, PuzzleModel
from models.db_schemas.puzzle_attempt_document import PuzzleAttemptDocument
from models.enums import PuzzleField, PuzzleSource
from schemas import PracticeAnswerData, PracticeData


class PracticeController:
    def __init__(self, puzzle_model: PuzzleModel, attempt_model: PuzzleAttemptModel, report_model: GameReportModel) -> None:
        self.puzzle_model = puzzle_model
        self.attempt_model = attempt_model
        self.report_model = report_model

    async def next_puzzle(self, user_id: ObjectId, focus: PracticeFocus = PracticeFocus.ANY, phase: Phase | None = None) -> PracticeData | None:
        seen_ids = await self.attempt_model.get_puzzle_ids_by_user(user_id)
        elo = await self.report_model.get_current_elo(user_id) or RatingSetting.DEFAULT_ELO
        themes = FOCUS_THEMES.get(focus.value)
        phase_value = phase.value if phase else None

        for window in (RatingSetting.NARROW, RatingSetting.WIDE):
            puzzles = await self.puzzle_model.get_by_filters(
                elo - window,
                elo + window,
                seen_ids,
                phase_value,
                themes,
                PracticeSetting.SAMPLE_SIZE,
            )
            if served := await self._serve(user_id, puzzles, focus, phase_value):
                return served
        return None

    async def answer(self, user_id: ObjectId, puzzle_id: str, moves: list[str]) -> PracticeAnswerData | None:
        if not await self._has_open_attempt(user_id, puzzle_id):
            return None

        puzzle = (await self.puzzle_model.get_by_ids([puzzle_id])).get(puzzle_id)
        if puzzle is None:
            return None

        line = self._line(puzzle)
        checked = check_answer(puzzle[PuzzleField.FEN.value], line, moves)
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

    async def _serve(self, user_id: ObjectId, puzzles: list[dict], focus: PracticeFocus, phase: str | None) -> PracticeData | None:
        for puzzle in puzzles:
            puzzle_id = puzzle[PuzzleField.ID.value]
            attempt = PuzzleAttemptDocument(user_id=user_id, puzzle_id=puzzle_id, source=PuzzleSource.PRACTICE.value)
            if not await self.attempt_model.reserve_attempt(attempt):
                continue
            return PracticeData(
                puzzle_id=puzzle_id,
                fen=puzzle[PuzzleField.FEN.value],
                color=puzzle[PuzzleField.COLOR.value],
                rating=puzzle[PuzzleField.RATING.value],
                moves_to_solve=(len(self._line(puzzle)) + 1) // 2,
                focus=focus.value,
                phase=phase,
            )
        return None

    async def _has_open_attempt(self, user_id: ObjectId, puzzle_id: str) -> bool:
        attempt = await self.attempt_model.get_by_puzzle(user_id, puzzle_id)
        return attempt is not None and attempt.solved is None and attempt.source == PuzzleSource.PRACTICE.value

    @staticmethod
    def _line(puzzle: dict) -> list[str]:
        line = puzzle[PuzzleField.BEST_LINE.value][: PracticeSetting.MAX_PLIES]
        return line if len(line) % 2 else line[:-1]
    