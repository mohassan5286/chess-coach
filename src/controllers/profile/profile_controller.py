import asyncio
from datetime import UTC, datetime, timedelta

from bson import ObjectId
from core.constants import ALL_TIME_START, RECENT_GAMES

from controllers.enums import ProfileField
from core.enums import Phase
from models.auth.user_model import UserModel
from models.enums import RECENT_METRICS, ReportMetric
from models.game_review.game_report_model import GameReportModel
from schemas import ProfileData

PROFILE_METRICS = {
    ProfileField.GAMES: ReportMetric.GAMES,
    ProfileField.RESULTS: ReportMetric.RESULTS,
    ProfileField.ACCURACY: ReportMetric.ACCURACY,
    ProfileField.ESTIMATED_ELO: ReportMetric.ESTIMATED_ELO,
    ProfileField.PHASES_ACCURACY: ReportMetric.PHASES_ACCURACY,
    ProfileField.OPENINGS: ReportMetric.OPENINGS,
}


class ProfileController:
    def __init__(self, report_model: GameReportModel, user_model: UserModel) -> None:
        self.report_model = report_model
        self.user_model = user_model

    async def get_profile(self, user_id: ObjectId) -> ProfileData | None:
        user = await self.user_model.get_by_id(user_id)
        if user is None:
            return None

        games, results, accuracy, elo, phases, openings = await asyncio.gather(
            self._summary(user_id, ProfileField.GAMES),
            self._summary(user_id, ProfileField.RESULTS),
            self._summary(user_id, ProfileField.ACCURACY),
            self._summary(user_id, ProfileField.ESTIMATED_ELO),
            self._summary(user_id, ProfileField.PHASES_ACCURACY),
            self._summary(user_id, ProfileField.OPENINGS),
        )
        games, results, accuracy, elo, phases = map(self._first, (games, results, accuracy, elo, phases))
        top_opening = openings[0] if openings else {}

        return ProfileData(
            username=user.username,
            total_games=games.get("games", 0),
            wins=results.get("wins", 0),
            draws=results.get("draws", 0),
            losses=results.get("losses", 0),
            accuracy=accuracy.get("accuracy"),
            estimated_elo=elo.get("estimated_elo"),
            top_opening=top_opening.get("opening"),
            phases_accuracy=phases.get("phases_accuracy", {phase.value: None for phase in Phase}),
        )

    async def _summary(self, user_id: ObjectId, field: ProfileField) -> list[dict]:
        metric = PROFILE_METRICS[field]
        last_n = RECENT_GAMES if metric in RECENT_METRICS else None
        end = datetime.now(UTC) + timedelta(days=1)
        return await self.report_model.get_summary(user_id, metric, ALL_TIME_START, end, last_n=last_n)

    @staticmethod
    def _first(rows: list[dict]) -> dict:
        return rows[0] if rows else {}
    