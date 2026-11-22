# controllers/puzzle_controller.py (complete: rerank + per-mistake puzzle limit)
import asyncio
import logging
import math
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import NamedTuple

import chess
from bson import ObjectId

from controllers.enums import (
    TAG_THEMES,
    AnchorSetting,
    AnswerStatus,
    PieceValue,
    ProfileField,
    PuzzleTag,
    RatingSetting,
    RerankSetting,
    ScoreSetting,
    SearchSetting,
    ServeSetting,
    SeverityWeight,
)
from helpers.chess_embedder import ChessEmbedder
# from models import MistakeModel, PuzzleAttemptModel, PuzzleModel 
from models.db_schemas import MistakeDocument, PuzzleAttemptDocument
from models.enums import AgentMetric, PuzzleField
from models.enums.puzzle import PuzzleSource
from models.puzzle_vector_model import PuzzleVectorModel
from schemas import PuzzleAnswerData, PuzzleData

logger = logging.getLogger(__name__)

ALL_TIME_START = datetime(2026, 1, 1, tzinfo=UTC)


class Anchor(NamedTuple):
    tag: str
    mistake: MistakeDocument
    tag_scores: dict[str, float]


class Recommendation(NamedTuple):
    anchor: Anchor
    puzzle_ids: list[str]
    puzzles: dict[str, dict]


class PuzzleController:
    def __init__(
        self,
        mistake_model,
        report_model,
        puzzle_model,
        attempt_model,
        embedder,
        vector_model,
    ) -> None:
        self.mistake_model = mistake_model
        self.report_model = report_model
        self.puzzle_model = puzzle_model
        self.attempt_model = attempt_model
        self.embedder = embedder
        self.vector_model = vector_model

    async def next_puzzle(self, user_id: ObjectId) -> PuzzleData | None:
        seen_ids = await self.attempt_model.get_puzzle_ids_by_user(user_id)
        recommendation = await self.recommend(user_id, seen_ids)
        if recommendation is None:
            return None
        mistake_id = recommendation.anchor.mistake.id
        for puzzle_id in recommendation.puzzle_ids:
            puzzle = recommendation.puzzles[puzzle_id]
            attempt = PuzzleAttemptDocument(user_id=user_id, puzzle_id=puzzle_id, mistake_id=mistake_id)
            if not await self.attempt_model.create_attempt(attempt):
                continue
            logger.info(
                "served puzzle=%s color=%s rating=%s first_move=%s tags=%s fen=%s",
                puzzle_id,
                puzzle[PuzzleField.COLOR.value],
                puzzle[PuzzleField.RATING.value],
                puzzle[PuzzleField.BEST_LINE.value][0],
                puzzle[PuzzleField.TAGS.value],
                puzzle[PuzzleField.FEN.value],
            )
            line = self._trim(puzzle[PuzzleField.BEST_LINE.value])
            return PuzzleData(
                puzzle_id=puzzle_id,
                fen=puzzle[PuzzleField.FEN.value],
                color=puzzle[PuzzleField.COLOR.value],
                rating=puzzle[PuzzleField.RATING.value],
                moves_to_solve=(len(line) + 1) // 2,
                focus_tag=recommendation.anchor.tag,
            )
        return None

    async def answer(self, user_id: ObjectId, puzzle_id: str, moves: list[str]) -> PuzzleAnswerData | None:
        attempt = await self.attempt_model.get_by_puzzle(user_id, puzzle_id)
        if attempt is None or attempt.solved is not None or attempt.source != PuzzleSource.MISTAKE.value:
            return None
        puzzle = (await self.puzzle_model.get_by_ids([puzzle_id])).get(puzzle_id)
        if puzzle is None:
            return None
        line = self._trim(puzzle[PuzzleField.BEST_LINE.value])
        checked = self._check(puzzle[PuzzleField.FEN.value], line, moves)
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

    async def recommend(self, user_id: ObjectId, seen_ids: set[str] | None = None) -> Recommendation | None:
        seen_ids = seen_ids or set()
        used = await self.attempt_model.get_mistake_counts(user_id)
        ranked = await self.rank_anchors(user_id)
        open_anchors = [a for a in ranked if used.get(a.mistake.id, 0) < AnchorSetting.MAX_PUZZLES]
        anchors = open_anchors[: SearchSetting.MAX_ANCHORS]
        elo = await self.current_elo(user_id)

        for anchor in anchors:
            themes = TAG_THEMES.get(anchor.tag)
            logger.info(
                "anchor tag=%s kind=%s phase=%s themes=%s elo=%s served=%s fen=%s",
                anchor.tag,
                anchor.mistake.kind,
                anchor.mistake.phase,
                themes,
                elo,
                used.get(anchor.mistake.id, 0),
                anchor.mistake.fen_before,
            )
            vectors = await asyncio.to_thread(self.embedder.embed, [anchor.mistake.fen_before])
            for window in (RatingSetting.NARROW, RatingSetting.WIDE):
                hits = await self._search_fresh(
                    vectors[0], anchor.mistake.phase, elo - window, elo + window, seen_ids, themes
                )
                if not hits:
                    logger.info("no fresh puzzle with window=%s", window)
                    continue
                puzzles = await self.puzzle_model.get_by_ids([puzzle_id for puzzle_id, _ in hits])
                ids = self._rerank(anchor.mistake, hits, puzzles)
                if ids:
                    logger.info("matched with window=%s", window)
                    return Recommendation(anchor, ids, puzzles)
        return None

    async def current_elo(self, user_id: ObjectId) -> int:
        recent = await self._elo_since(user_id, datetime.now(UTC) - timedelta(days=RatingSetting.ELO_DAYS))
        if recent is not None:
            return recent
        all_time = await self._elo_since(user_id, ALL_TIME_START)
        return all_time if all_time is not None else RatingSetting.DEFAULT_ELO

    async def _elo_since(self, user_id: ObjectId, start: datetime) -> int | None:
        rows = await self.report_model.get_progress(
            user_id,
            AgentMetric(ProfileField.ESTIMATED_ELO.value),
            start,
            datetime.now(UTC) + timedelta(days=1),
            "UTC",
        )
        value = rows[0].get(ProfileField.ESTIMATED_ELO.value) if rows else None
        return int(value) if value is not None else None

    async def _search_fresh(
        self,
        vector: list[float],
        phase: str,
        low: int,
        high: int,
        seen_ids: set[str],
        themes: list[str] | None = None,
    ) -> list[tuple[str, float]]:
        offset = 0
        while offset < SearchSetting.MAX_OFFSET:
            hits = await self.vector_model.get_by_vector(
                vector, low, high, phase, SearchSetting.PAGE_SIZE, offset, themes
            )
            if not hits:
                break
            fresh = [(puzzle_id, score) for puzzle_id, score in hits if puzzle_id not in seen_ids]
            logger.info(
                "page offset=%s rating=%s-%s hits=%s seen_skipped=%s top=%.4f last=%.4f",
                offset,
                low,
                high,
                len(hits),
                len(hits) - len(fresh),
                hits[0][1],
                hits[-1][1],
            )
            if fresh:
                return fresh
            offset += SearchSetting.PAGE_SIZE
        return []

    def _rerank(
        self, mistake: MistakeDocument, hits: list[tuple[str, float]], puzzles: dict[str, dict]
    ) -> list[str]:
        board = chess.Board(mistake.fen_before)
        shape = self._shape(board, mistake.best_line[0] if mistake.best_line else None)
        scored = []
        for puzzle_id, vector_score in hits:
            puzzle = puzzles.get(puzzle_id)
            if puzzle is None:
                continue
            scored.append((vector_score + self._bonus(board, shape, puzzle), vector_score, puzzle_id))
        scored.sort(reverse=True)
        for final, vector_score, puzzle_id in scored[: RerankSetting.LOG_TOP.value]:
            logger.info("rerank puzzle=%s vector=%.4f final=%.4f", puzzle_id, vector_score, final)
        return [puzzle_id for _, _, puzzle_id in scored]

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
        gap = abs(PuzzleController._material(board) - PuzzleController._material(anchor_board))
        bonus -= RerankSetting.MATERIAL_PENALTY.value * min(gap, RerankSetting.MATERIAL_CAP.value) / RerankSetting.MATERIAL_CAP.value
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

    async def rank_anchors(self, user_id: ObjectId, exclude_ids: set[ObjectId] | None = None) -> list[Anchor]:
        now = datetime.now(UTC)
        mistakes = await self.mistake_model.get_since(user_id, now - timedelta(days=ScoreSetting.MAX_AGE_DAYS))
        mistakes = [m for m in mistakes if not exclude_ids or m.id not in exclude_ids]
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

        if not tag_scores:
            return []

        untagged = PuzzleTag.UNTAGGED.value
        order = sorted((t for t in tag_scores if t != untagged), key=tag_scores.get, reverse=True)
        if untagged in tag_scores:
            order.append(untagged)

        scores = dict(tag_scores)
        anchors: list[Anchor] = []
        seen: set[ObjectId] = set()
        for tag in order:
            for _, mistake in sorted(by_tag[tag], key=lambda item: item[0], reverse=True):
                if mistake.id not in seen:
                    seen.add(mistake.id)
                    anchors.append(Anchor(tag, mistake, scores))
        return anchors

    @staticmethod
    def _score(mistake: MistakeDocument, now: datetime) -> float:
        age_days = (now - mistake.created_at).total_seconds() / 86400
        return SeverityWeight[mistake.kind.upper()] * math.exp(-age_days / ScoreSetting.DECAY_DAYS)

    @staticmethod
    def _trim(best_line: list[str]) -> list[str]:
        line = best_line[: ServeSetting.MAX_PLIES]
        return line if len(line) % 2 else line[:-1]

    @staticmethod
    def _parse(board: chess.Board, text: str) -> chess.Move | None:
        for parse in (board.parse_san, board.parse_uci):
            try:
                return parse(text)
            except ValueError:
                continue
        return None

    @staticmethod
    def _check(fen: str, line: list[str], moves: list[str]) -> tuple[AnswerStatus, str | None] | None:
        board = chess.Board(fen)
        for i, text in enumerate(moves):
            if 2 * i >= len(line):
                return None
            expected = board.parse_san(line[2 * i])
            if PuzzleController._parse(board, text) != expected:
                return AnswerStatus.FAILED, None
            board.push(expected)
            if 2 * i + 1 >= len(line):
                return (AnswerStatus.SOLVED, None) if i == len(moves) - 1 else None
            board.push_san(line[2 * i + 1])
        return (AnswerStatus.CONTINUE, line[2 * len(moves) - 1]) if moves else None
    