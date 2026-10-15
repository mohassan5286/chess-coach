import os
from pathlib import Path
from typing import Any

import config
from review.analyze import analyze_pgn

from controllers.base_controller import BaseController
from controllers.enums import (
    ECOCode,
    GameReviewDefault,
    GameReviewMoveKey,
    GameReviewSourceKey,
    GameReviewSummaryKey,
)


class GameReviewController(BaseController):
    def __init__(self) -> None:
        super().__init__()
        self._reviews: dict[str, dict[str, Any]] = {}

    def game_review(self, pgn: str) -> dict[str, Any]:
        if pgn not in self._reviews:
            self._configure_stockfish()

            try:
                report = analyze_pgn(pgn)
            except Exception as e:
                raise RuntimeError(
                    f"Chess game analysis failed: {e}"
                ) from e

            if not report:
                raise RuntimeError("Chess game analysis returned no report")

            self._reviews[pgn] = {
                GameReviewSourceKey.SUMMARY: self._format_summary(report),
                GameReviewSourceKey.MOVES: self._format_moves(report),
            }

        return self._reviews[pgn]

    def _configure_stockfish(self) -> None:
        stockfish_path = str(
            Path(self.settings.STOCKFISH_PATH).resolve()
        )
        os.environ["STOCKFISH_PATH"] = stockfish_path
        config.STOCKFISH_PATH = stockfish_path

        if hasattr(config, "EngineConfig"):
            config.EngineConfig.STOCKFISH_PATH = stockfish_path

    @staticmethod
    def _format_summary(report: dict[str, Any]) -> dict[str, Any]:
        summary = report.get(GameReviewSourceKey.SUMMARY, {})
        headers = report.get(GameReviewSourceKey.HEADERS, {})
        opening = summary.get(GameReviewSourceKey.OPENING)

        if not opening:
            eco = headers.get(GameReviewSourceKey.ECO, "")
            opening = ECOCode.__members__.get(eco)

            opening = (
                opening.value
                if opening
                else GameReviewDefault.UNKNOWN_OPENING
            )

        return {
            GameReviewSummaryKey.GAME_ACCURACY: summary.get(
                GameReviewSourceKey.ACCURACY, {}
            ),
            GameReviewSummaryKey.ESTIMATED_ELO: summary.get(
                GameReviewSourceKey.ESTIMATED_RATING, {}
            ),
            GameReviewSummaryKey.PHASES: summary.get(
                GameReviewSourceKey.PHASES, {}
            ),
            GameReviewSummaryKey.MOVE_CLASSIFICATION_COUNTS: summary.get(
                GameReviewSourceKey.COUNTS, {}
            ),
            GameReviewSummaryKey.OPENING: opening,
        }

    @staticmethod
    def _format_moves(report: dict[str, Any]) -> list[dict[str, Any]]:
        moves_data = []

        for move in report.get(GameReviewSourceKey.MOVES, []):
            best_move = move.get(GameReviewSourceKey.BEST_MOVE) or {}
            top_moves = (
                best_move.get(GameReviewSourceKey.LINE, [])
                if isinstance(best_move, dict)
                else []
            )

            moves_data.append({
                GameReviewMoveKey.PLY: move.get(GameReviewSourceKey.PLY),
                GameReviewMoveKey.COLOR: move.get(GameReviewSourceKey.COLOR),
                GameReviewMoveKey.SAN: move.get(GameReviewSourceKey.SAN),
                GameReviewMoveKey.FEN_BEFORE: move.get(
                    GameReviewSourceKey.FEN_BEFORE
                ),
                GameReviewMoveKey.FEN_AFTER: move.get(
                    GameReviewSourceKey.FEN_AFTER
                ),
                GameReviewMoveKey.TOP_MOVES: top_moves,
                GameReviewMoveKey.WIN_BEFORE: move.get(
                    GameReviewSourceKey.WIN_BEFORE, 0.0
                ),
                GameReviewMoveKey.WIN_AFTER: move.get(
                    GameReviewSourceKey.WIN_AFTER, 0.0
                ),
                GameReviewMoveKey.ACCURACY: move.get(
                    GameReviewSourceKey.ACCURACY, 0.0
                ),
                GameReviewMoveKey.CLASSIFICATION: move.get(
                    GameReviewSourceKey.CLASSIFICATION,
                ),
            })

        return moves_data
