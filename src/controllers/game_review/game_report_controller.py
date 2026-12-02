import logging
import re
from collections import Counter
from typing import Any

import chess
from review.summary import move_phases

from chess_core.tactic_tags import mistake_tags, strength_tags
from controllers.enums import (
    GameReviewMoveKey,
    GameReviewSummaryKey,
    ToolAnalysisKey,
)
from core.enums import (
    ClassificationGroup,
    Color,
    GameResult,
    PGNResult,
)
from models.enums import MistakeField

from .game_review_controller import GameReviewController

logger = logging.getLogger(__name__)

Move = dict[str, Any]


class GameReportController:
    def __init__(self, review_controller: GameReviewController) -> None:
        self.review_controller = review_controller

    def generate_report(self, pgn: str, user_color: str) -> dict[str, Any]:
        review = self.review_controller.game_review(pgn)
        color = Color(user_color.strip().lower()).value
        moves = review[ToolAnalysisKey.MOVES]
        if not moves:
            raise ValueError("Game review contains no moves")

        stats = review[ToolAnalysisKey.SUMMARY]
        phases = move_phases(moves)
        missed = set(ClassificationGroup.MISSED.value)
        strong = set(ClassificationGroup.STRONG.value)
        
        mine = [i for i, m in enumerate(moves) if m[GameReviewMoveKey.COLOR] == color]
        classification = {i: self._classification(moves[i]) for i in mine}
        class_counts = Counter(classification.values())
        missed_moves = [i for i in mine if classification[i] in missed]
        strong_moves = [i for i in mine if classification[i] in strong]

        return {
            "color": color,
            "opening": stats[GameReviewSummaryKey.OPENING]["name"],
            "result": self._result(pgn, moves[-1], color),
            "accuracy": stats[GameReviewSummaryKey.GAME_ACCURACY][color],
            "estimated_elo": stats[GameReviewSummaryKey.ESTIMATED_ELO][color],
            "phases_accuracy": {
                phase: sides[color]["accuracy"]
                for phase, sides in stats[GameReviewSummaryKey.PHASES].items()
                if sides.get(color) is not None
            },
            "total_moves": len(mine),
            "total_phase_moves": dict(Counter(phases[i] for i in mine)),
            "missed_move_counts": {c.value: class_counts[c] for c in sorted(missed)},
            "strong_move_counts": {c.value: class_counts[c] for c in sorted(strong)},
            "mistakes_by_phase": dict(Counter(phases[i] for i in missed_moves)),
            "theme_counts": dict(Counter(tag for i in missed_moves for tag in self._missed_tags(moves, i))),
            "strength_counts": dict(Counter(tag for i in strong_moves for tag in self._strong_tags(moves, i)))
        }

    def mistakes(self, pgn: str, user_color: str) -> list[dict[str, Any]]:
        moves = self.review_controller.game_review(pgn)[ToolAnalysisKey.MOVES]
        color = Color(user_color.strip().lower()).value
        phases = move_phases(moves)
        missed = set(ClassificationGroup.MISSED.value)
        return [
            {
                MistakeField.FEN_BEFORE: move[GameReviewMoveKey.FEN_BEFORE],
                MistakeField.PLAYED: move[GameReviewMoveKey.SAN],
                MistakeField.BEST_LINE: move[GameReviewMoveKey.TOP_MOVES],
                MistakeField.KIND: self._classification(move),
                MistakeField.TAGS: self._missed_tags(moves, i),
                MistakeField.PHASE: phases[i],
            }
            for i, move in enumerate(moves)
            if move[GameReviewMoveKey.COLOR] == color
            and self._classification(move) in missed
            and move[GameReviewMoveKey.TOP_MOVES]
        ]

    def _missed_tags(self, moves: list[Move], index: int) -> list[str]:
        try:
            current = moves[index]
            following = moves[index + 1] if index + 1 < len(moves) else None
            board, move = self._board_and_move(current)
            if move is None:
                return []
            replies = following[GameReviewMoveKey.TOP_MOVES] if following else []
            tags = mistake_tags(board, move, current[GameReviewMoveKey.TOP_MOVES], replies)
            return sorted(tags)
        except Exception:
            logger.exception("Mistake tagging failed (move index %s)", index)
            return []

    def _strong_tags(self, moves: list[Move], index: int) -> list[str]:
        try:
            current = moves[index]
            board, move = self._board_and_move(current)
            if move is None:
                return []

            previous = None
            if index:
                previous_board, previous_move = self._board_and_move(moves[index - 1])
                if previous_move:
                    previous = (previous_board, previous_move)

            tags = strength_tags(board, move, current[GameReviewMoveKey.TOP_MOVES], previous)
            return sorted(tags)
        except Exception:
            logger.exception("Strength tagging failed (move index %s)", index)
            return []

    @staticmethod
    def _board_and_move(move: Move) -> tuple[chess.Board, chess.Move | None]:
        board = chess.Board(move[GameReviewMoveKey.FEN_BEFORE])
        try:
            return board, board.parse_san(move[GameReviewMoveKey.SAN])
        except ValueError:
            return board, None

    @staticmethod
    def _classification(move: Move) -> str:
        value = move[GameReviewMoveKey.CLASSIFICATION]
        return str(getattr(value, "value", value))

    @staticmethod
    def _result(pgn: str, last_move: Move, color: str) -> str:
        tag = re.search(r'\[Result\s+"([^"]+)"', pgn)
        result = tag.group(1) if tag else None
        if result == PGNResult.DRAW.value:
            return GameResult.DREW.value

        winner = {
            PGNResult.WHITE_WINS.value: Color.WHITE.value,
            PGNResult.BLACK_WINS.value: Color.BLACK.value,
        }.get(result)
        if winner is None and last_move[GameReviewMoveKey.SAN].endswith("#"):
            winner = last_move[GameReviewMoveKey.COLOR]

        if winner is None:
            return GameResult.UNKNOWN.value
        return (GameResult.WON if winner == color else GameResult.LOST).value
    