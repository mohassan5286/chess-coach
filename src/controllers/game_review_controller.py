from typing import Any

import config
from review.analyze import analyze_pgn

from controllers.enums import (
    AnalysisKey,
    GameReviewDefault,
    GameReviewMoveKey,
    GameReviewSummaryKey,
)
from helpers import get_settings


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
                AnalysisKey.SUMMARY: self._format_summary(analysis),
                AnalysisKey.MOVES: self._format_moves(analysis),
            }

        return self._reviews[pgn]

    @staticmethod
    def _format_summary(analysis: dict[str, Any]) -> dict[str, Any]:
        summary = analysis.get(AnalysisKey.SUMMARY, {})
        opening = summary.get(AnalysisKey.OPENING) or {
            "eco": None,
            "name": GameReviewDefault.UNKNOWN_OPENING,
        }

        return {
            GameReviewSummaryKey.GAME_ACCURACY: summary.get(
                AnalysisKey.ACCURACY, {}
            ),
            GameReviewSummaryKey.ESTIMATED_ELO: summary.get(
                AnalysisKey.ESTIMATED_RATING, {}
            ),
            GameReviewSummaryKey.PHASES: summary.get(
                AnalysisKey.PHASES, {}
            ),
            GameReviewSummaryKey.MOVE_CLASSIFICATION_COUNTS: summary.get(
                AnalysisKey.CLASSIFICATION_COUNTS, {}
            ),
            GameReviewSummaryKey.OPENING: opening,
        }

    @staticmethod
    def _format_moves(analysis: dict[str, Any]) -> list[dict[str, Any]]:
        moves_data = []
        for move in analysis.get(AnalysisKey.MOVES, []):
            best_move = move.get(AnalysisKey.BEST_MOVE) or {}
            top_moves = best_move.get(AnalysisKey.LINE, [])

            moves_data.append({
                GameReviewMoveKey.PLY: move.get(AnalysisKey.PLY),
                GameReviewMoveKey.COLOR: move.get(AnalysisKey.COLOR),
                GameReviewMoveKey.SAN: move.get(AnalysisKey.SAN),
                GameReviewMoveKey.FEN_BEFORE: move.get(
                    AnalysisKey.FEN_BEFORE
                ),
                GameReviewMoveKey.FEN_AFTER: move.get(
                    AnalysisKey.FEN_AFTER
                ),
                GameReviewMoveKey.TOP_MOVES: top_moves,
                GameReviewMoveKey.WIN_BEFORE: move.get(
                    AnalysisKey.WIN_BEFORE, 0.0
                ),
                GameReviewMoveKey.WIN_AFTER: move.get(
                    AnalysisKey.WIN_AFTER, 0.0
                ),
                GameReviewMoveKey.ACCURACY: move.get(
                    AnalysisKey.ACCURACY, 0.0
                ),
                GameReviewMoveKey.CLASSIFICATION: move.get(
                    AnalysisKey.CLASSIFICATION,
                ),
            })

        return moves_data
