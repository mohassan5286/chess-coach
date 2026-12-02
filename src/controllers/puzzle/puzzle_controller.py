import asyncio
import math
from collections import defaultdict
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from typing import NamedTuple

import chess
from bson import ObjectId

from chess_core import ChessEmbedder
from controllers.enums import (
    TAG_THEMES,
    AnswerStatus,
    PieceValue,
    PuzzleTag,
    RatingSetting,
    RerankSetting,
    ScoreSetting,
    SearchSetting,
    ServeSetting,
    SeverityWeight,
)
from controllers.puzzle.answer_checker import check_answer
from core.constants import SECONDS_PER_DAY
from models import GameReportModel, MistakeModel, PuzzleAttemptModel, PuzzleModel
from models.db_schemas.mistake_document import MistakeDocument
from models.db_schemas.puzzle_attempt_document import PuzzleAttemptDocument
from models.enums import PuzzleField, PuzzleSource
from models.puzzle.puzzle_vector_model import PuzzleVectorModel
from schemas import PuzzleAnswerData, PuzzleData


class Anchor(NamedTuple):
    tag: str
    mistake: MistakeDocument


class Recommendation(NamedTuple):
    anchor: Anchor
    puzzle_ids: list[str]
    puzzles: dict[str, dict]


class PuzzleController:
    def __init__(self, mistake_model: MistakeModel, report_model: GameReportModel, puzzle_model: PuzzleModel, attempt_model: PuzzleAttemptModel, embedder: ChessEmbedder, vector_model: PuzzleVectorModel) -> None:
        self.mistake_model = mistake_model
        self.report_model = report_model
        self.puzzle_model = puzzle_model
        self.attempt_model = attempt_model
        self.embedder = embedder
        self.vector_model = vector_model

    async def next_puzzle(self, user_id: ObjectId) -> PuzzleData | None:
        seen_ids = await self.attempt_model.get_puzzle_ids_by_user(user_id)
        async for recommendation in self._recommendations(user_id, seen_ids):
            puzzle = await self._reserve(user_id, recommendation)
            if puzzle is not None:
                return puzzle
        return None

    async def answer(self, user_id: ObjectId, puzzle_id: str, moves: list[str]) -> PuzzleAnswerData | None:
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
            return PuzzleAnswerData(result=status.value, reply=reply)

        solved = status == AnswerStatus.SOLVED
        if not await self.attempt_model.set_solved(user_id, puzzle_id, solved):
            return None
        return PuzzleAnswerData(
            result=status.value,
            solution=None if solved else line,
            tags=puzzle[PuzzleField.TAGS.value],
        )

    async def rank_anchors(self, user_id: ObjectId) -> list[Anchor]:
        now = datetime.now(UTC)
        mistakes = await self.mistake_model.get_since(user_id, now - timedelta(days=ScoreSetting.MAX_AGE_DAYS))

        window_start = now - timedelta(days=ScoreSetting.WINDOW_DAYS)
        recent = [m for m in mistakes if m.created_at >= window_start]
        if len(recent) >= ScoreSetting.MIN_MISTAKES:
            mistakes = recent

        tag_scores: dict[str, float] = defaultdict(float)
        by_tag: dict[str, list[tuple[float, MistakeDocument]]] = defaultdict(list)
        for mistake in mistakes:
            score = self._score(mistake, now)
            for tag in mistake.tags or [PuzzleTag.UNTAGGED.value]:
                tag_scores[tag] += score
                by_tag[tag].append((score, mistake))

        anchors: list[Anchor] = []
        seen: set[ObjectId] = set()
        for tag in self._tag_order(tag_scores):
            for _, mistake in sorted(by_tag[tag], key=lambda item: item[0], reverse=True):
                if mistake.id not in seen:
                    seen.add(mistake.id)
                    anchors.append(Anchor(tag, mistake))
        return anchors

    async def _recommendations(self, user_id: ObjectId, seen_ids: set[str]) -> AsyncIterator[Recommendation]:
        used = await self.attempt_model.get_mistake_counts(user_id)
        ranked = await self.rank_anchors(user_id)
        open_anchors = [a for a in ranked if used.get(a.mistake.id, 0) < ServeSetting.MAX_PUZZLES]
        elo = await self.report_model.get_current_elo(user_id) or RatingSetting.DEFAULT_ELO

        for anchor in open_anchors[: SearchSetting.MAX_ANCHORS]:
            recommendation = await self._recommend_for(anchor, elo, seen_ids)
            if recommendation is not None:
                yield recommendation

    async def _recommend_for(self, anchor: Anchor, elo: int, seen_ids: set[str]) -> Recommendation | None:
        themes = TAG_THEMES.get(anchor.tag)
        vectors = await asyncio.to_thread(self.embedder.embed, [anchor.mistake.fen_before])

        for window in (RatingSetting.NARROW, RatingSetting.WIDE):
            hits = await self._search_fresh(vectors[0], anchor.mistake.phase, elo - window, elo + window, seen_ids, themes)
            if not hits:
                continue
            puzzles = await self.puzzle_model.get_by_ids([puzzle_id for puzzle_id, _ in hits])
            ids = self._rerank(anchor.mistake, hits, puzzles)
            if ids:
                return Recommendation(anchor, ids, puzzles)
        return None

    async def _search_fresh(self, vector: list[float], phase: str, low: int, high: int, seen_ids: set[str], themes: list[str] | None = None) -> list[tuple[str, float]]:
        for offset in range(0, SearchSetting.MAX_OFFSET, SearchSetting.PAGE_SIZE):
            hits = await self.vector_model.get_by_vector(vector, low, high, phase, SearchSetting.PAGE_SIZE, offset, themes)
            if not hits:
                break
            fresh = [(puzzle_id, score) for puzzle_id, score in hits if puzzle_id not in seen_ids]
            if fresh:
                return fresh
        return []

    async def _reserve(self, user_id: ObjectId, recommendation: Recommendation) -> PuzzleData | None:
        anchor = recommendation.anchor
        for puzzle_id in recommendation.puzzle_ids:
            puzzle = recommendation.puzzles[puzzle_id]
            attempt = PuzzleAttemptDocument(user_id=user_id, puzzle_id=puzzle_id, mistake_id=anchor.mistake.id)
            if not await self.attempt_model.reserve_attempt(attempt):
                continue
            return PuzzleData(
                puzzle_id=puzzle_id,
                fen=puzzle[PuzzleField.FEN.value],
                color=puzzle[PuzzleField.COLOR.value],
                rating=puzzle[PuzzleField.RATING.value],
                moves_to_solve=(len(self._line(puzzle)) + 1) // 2,
                focus_tag=anchor.tag,
            )
        return None

    async def _has_open_attempt(self, user_id: ObjectId, puzzle_id: str) -> bool:
        attempt = await self.attempt_model.get_by_puzzle(user_id, puzzle_id)
        return attempt is not None and attempt.solved is None and attempt.source == PuzzleSource.MISTAKE.value

    def _rerank(self, mistake: MistakeDocument, hits: list[tuple[str, float]], puzzles: dict[str, dict]) -> list[str]:
        board = chess.Board(mistake.fen_before)
        shape = self._shape(board, mistake.best_line[0] if mistake.best_line else None)

        scored = [
            (vector_score + self._bonus(board, shape, puzzles[puzzle_id]), puzzle_id)
            for puzzle_id, vector_score in hits
            if puzzle_id in puzzles
        ]
        scored.sort(reverse=True)
        return [puzzle_id for _, puzzle_id in scored]

    @staticmethod
    def _bonus(anchor_board: chess.Board, anchor_shape: tuple[int, int] | None, puzzle: dict) -> float:
        board = chess.Board(puzzle[PuzzleField.FEN.value])
        bonus = 0.0

        if board.turn != anchor_board.turn:
            bonus -= RerankSetting.SIDE_PENALTY.value

        shape = PuzzleController._shape(board, puzzle[PuzzleField.BEST_LINE.value][0])
        if anchor_shape and shape:
            if shape == anchor_shape:
                bonus += RerankSetting.CAPTURE_FULL.value
            elif shape[1] == anchor_shape[1]:
                bonus += RerankSetting.CAPTURE_VICTIM.value

        material_gap = abs(PuzzleController._material(board) - PuzzleController._material(anchor_board))
        cap = RerankSetting.MATERIAL_CAP.value
        bonus -= RerankSetting.MATERIAL_PENALTY.value * min(material_gap, cap) / cap

        mine, other = anchor_board.piece_map(), board.piece_map()
        same = sum(1 for square, piece in mine.items() if other.get(square) == piece)
        bonus += RerankSetting.OVERLAP_BONUS.value * same / max(len(mine), len(other))
        return bonus

    @staticmethod
    def _shape(board: chess.Board, san: str | None) -> tuple[int, int] | None:
        if not san:
            return None
        try:
            move = board.parse_san(san)
        except ValueError:
            return None
        if not board.is_capture(move):
            return None
        victim = chess.PAWN if board.is_en_passant(move) else board.piece_type_at(move.to_square)
        return board.piece_type_at(move.from_square), victim

    @staticmethod
    def _material(board: chess.Board) -> int:
        return sum(PieceValue[chess.piece_name(p.piece_type).upper()].value for p in board.piece_map().values())

    @staticmethod
    def _tag_order(scores: dict[str, float]) -> list[str]:
        untagged = PuzzleTag.UNTAGGED.value
        order = sorted((t for t in scores if t != untagged), key=scores.get, reverse=True)
        if untagged in scores:
            order.append(untagged)
        return order

    @staticmethod
    def _score(mistake: MistakeDocument, now: datetime) -> float:
        age_days = (now - mistake.created_at).total_seconds() / SECONDS_PER_DAY
        return SeverityWeight[mistake.kind.upper()] * math.exp(-age_days / ScoreSetting.DECAY_DAYS)

    @staticmethod
    def _line(puzzle: dict) -> list[str]:
        line = puzzle[PuzzleField.BEST_LINE.value][: ServeSetting.MAX_PLIES]
        return line if len(line) % 2 else line[:-1]
    