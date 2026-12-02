from typing import Any

import config
from review.analyze import analyze_pgn

from controllers.enums import (
    GameReviewMoveKey,
    GameReviewSummaryKey,
    ToolAnalysisKey,
)
from core import get_settings
from core.enums import Default


class GameReviewController:
    def __init__(self) -> None:
        self._reviews: dict[str, dict[str, Any]] = {}
        config.STOCKFISH_PATH = get_settings().STOCKFISH_PATH

    def game_review(self, pgn: str) -> dict[str, Any]:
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

        return self._reviews[pgn]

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
    