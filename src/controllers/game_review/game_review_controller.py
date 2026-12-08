import re
from typing import Any

import config
from review.analyze import analyze_pgn

from controllers.enums import (
    GameReviewMoveKey,
    GameReviewSummaryKey,
    ToolAnalysisKey,
)
from core import get_settings
from core.enums import Color, Default, GameResult, PGNResult


class GameReviewController:
    def __init__(self) -> None:
        self._reviews: dict[str, dict[str, Any]] = {}
        config.STOCKFISH_PATH = get_settings().STOCKFISH_PATH

    def game_review(self, pgn: str, user_color: str | None = None) -> dict[str, Any]:
        if pgn not in self._reviews:
            try:
                analysis = analyze_pgn(pgn)
            except Exception as e:
                raise RuntimeError(f"Chess game analysis failed: {e}") from e

            if not analysis:
                raise RuntimeError("Chess game analysis returned an empty result")

            self._reviews[pgn] = {
                ToolAnalysisKey.SUMMARY: self._format_summary(analysis),
                ToolAnalysisKey.MOVES: self._format_moves(analysis),
            }

        review = self._reviews[pgn]
        moves = review[ToolAnalysisKey.MOVES]
        color = self._color(user_color)
        return {
            **review,
            ToolAnalysisKey.SUMMARY: {
                **review[ToolAnalysisKey.SUMMARY],
                GameReviewSummaryKey.COLOR: color,
                GameReviewSummaryKey.RESULT: self.result(pgn, moves[-1] if moves else None, color),
            },
        }

    @staticmethod
    def _color(user_color: str | None) -> str | None:
        return Color(user_color.strip().lower()).value if user_color else None

    @staticmethod
    def result(pgn: str, last_move: dict[str, Any] | None, color: str | None) -> str:
        tag = re.search(r'\[Result\s+"([^"]+)"', pgn)
        outcome = tag.group(1) if tag else None
        if outcome == PGNResult.DRAW.value:
            return GameResult.DREW.value

        winner = {
            PGNResult.WHITE_WINS.value: Color.WHITE.value,
            PGNResult.BLACK_WINS.value: Color.BLACK.value,
        }.get(outcome)
        if winner is None and last_move and last_move[GameReviewMoveKey.SAN].endswith("#"):
            winner = last_move[GameReviewMoveKey.COLOR]

        if winner is None or color is None:
            return GameResult.UNKNOWN.value
        return (GameResult.WON if winner == color else GameResult.LOST).value

    @staticmethod
    def _format_summary(analysis: dict[str, Any]) -> dict[str, Any]:
        summary = analysis.get(ToolAnalysisKey.SUMMARY, {})
        opening = summary.get(ToolAnalysisKey.OPENING) or {
            "eco": None,
            "name": Default.UNKNOWN_OPENING,
        }

        return {
            GameReviewSummaryKey.GAME_ACCURACY: summary.get(
                ToolAnalysisKey.ACCURACY, {}
            ),
            GameReviewSummaryKey.ESTIMATED_ELO: summary.get(
                ToolAnalysisKey.ESTIMATED_RATING, {}
            ),
            GameReviewSummaryKey.PHASES: summary.get(
                ToolAnalysisKey.PHASES, {}
            ),
            GameReviewSummaryKey.MOVE_CLASSIFICATION_COUNTS: summary.get(
                ToolAnalysisKey.CLASSIFICATION_COUNTS, {}
            ),
            GameReviewSummaryKey.OPENING: opening,
        }

    @staticmethod
    def _format_moves(analysis: dict[str, Any]) -> list[dict[str, Any]]:
        moves_data = []
        for move in analysis.get(ToolAnalysisKey.MOVES, []):
            best_move = move.get(ToolAnalysisKey.BEST_MOVE) or {}
            top_moves = best_move.get(ToolAnalysisKey.LINE, [])

            moves_data.append({
                GameReviewMoveKey.PLY: move.get(ToolAnalysisKey.PLY),
                GameReviewMoveKey.COLOR: move.get(ToolAnalysisKey.COLOR),
                GameReviewMoveKey.SAN: move.get(ToolAnalysisKey.SAN),
                GameReviewMoveKey.FEN_BEFORE: move.get(
                    ToolAnalysisKey.FEN_BEFORE
                ),
                GameReviewMoveKey.FEN_AFTER: move.get(
                    ToolAnalysisKey.FEN_AFTER
                ),
                GameReviewMoveKey.TOP_MOVES: top_moves,
                GameReviewMoveKey.WIN_BEFORE: move.get(
                    ToolAnalysisKey.WIN_BEFORE, 0.0
                ),
                GameReviewMoveKey.WIN_AFTER: move.get(
                    ToolAnalysisKey.WIN_AFTER, 0.0
                ),
                GameReviewMoveKey.ACCURACY: move.get(
                    ToolAnalysisKey.ACCURACY, 0.0
                ),
                GameReviewMoveKey.CLASSIFICATION: move.get(
                    ToolAnalysisKey.CLASSIFICATION,
                ),
            })

        return moves_data
    