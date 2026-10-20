import re
from typing import Any

from controllers import BaseController, GameReviewController
from controllers.enums import (
    ClassificationGroup,
    Color,
    GameResult,
    GameReviewMoveKey,
    GameReviewSourceKey,
    GameReviewSummaryKey,
    PGNResult,
    ReportEnum,
)

Move = dict[str, Any]


class GameReportController(BaseController):
    def __init__(self, review_controller: GameReviewController) -> None:
        super().__init__()
        self.review_controller = review_controller

    def generate_report(self, pgn: str, user_color: str) -> dict[str, Any]:
        review = self.review_controller.game_review(pgn)

        user = Color(user_color.strip().lower()).value
        user_moves = [m for m in review[GameReviewSourceKey.MOVES] if m[GameReviewMoveKey.COLOR] == user]

        return {
            "summary" : self._get_summary(pgn, review, user),
            "did_well": self._get_did_well(user_moves),
            "missed"  : self._get_missed(user_moves),
        }

    def _get_summary(self, pgn: str, review: dict[str, Any], user: str) -> dict[str, Any]:
        summary = review[GameReviewSourceKey.SUMMARY]
        moves   = review[GameReviewSourceKey.MOVES]

        return {
            "user_color": user,
            "result": self._get_result(pgn, moves[-1], user),
            "opening": summary[GameReviewSummaryKey.OPENING],
            "estimated_elo": summary[GameReviewSummaryKey.ESTIMATED_ELO][user],
            "accuracy": summary[GameReviewSummaryKey.GAME_ACCURACY][user],
            "phase_accuracy": {
                phase: sides[user]["accuracy"]
                for phase, sides in summary[GameReviewSummaryKey.PHASES].items()
            },
            "total_moves": sum(
                1 for move in moves if move[GameReviewMoveKey.COLOR] == user
            ),
        }
    
    @staticmethod
    def _get_did_well(user_moves: list[Move]) -> list[Move]:
        strong = ClassificationGroup.STRONG.value
        moves = sorted(
            (m for m in user_moves if m[GameReviewMoveKey.CLASSIFICATION] in strong),
            key=lambda m: strong.index(m[GameReviewMoveKey.CLASSIFICATION]),
        )
        return [
            {
                "fen_before": m[GameReviewMoveKey.FEN_BEFORE],
                "type": m[GameReviewMoveKey.CLASSIFICATION],
            }
            for m in moves[:ReportEnum.MAX_DID_WELL.value]
        ]

    def _get_missed(self, user_moves: list[Move]) -> list[Move]:
        moves = sorted(
            (
                m for m in user_moves
                if m[GameReviewMoveKey.CLASSIFICATION] in ClassificationGroup.MISSED.value
            ),
            key=self._swing,
        )
        return [
            {
                "fen_before": m[GameReviewMoveKey.FEN_BEFORE],
                "type": m[GameReviewMoveKey.CLASSIFICATION],
                "best": (m[GameReviewMoveKey.TOP_MOVES] or [None])[0],
                "swing": self._swing(m),
            }
            for m in moves[:ReportEnum.MAX_MISSED.value]
        ]

    @staticmethod
    def _swing(move: Move) -> float:
        return round(move[GameReviewMoveKey.WIN_AFTER] - move[GameReviewMoveKey.WIN_BEFORE], 2)

    @staticmethod
    def _get_result(pgn: str, last_move: Move, user: str) -> str:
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
        return (GameResult.WON if winner == user else GameResult.LOST).value
    