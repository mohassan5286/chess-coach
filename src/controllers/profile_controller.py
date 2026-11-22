from datetime import UTC, datetime, timedelta

from bson import ObjectId

from controllers.enums import ProfileField, ProfileSetting
from models.enums import AgentMetric, Phase
from models.user_model import UserModel
from schemas import ProfileData

ALL_TIME_START = datetime(2026, 1, 1, tzinfo=UTC)


class ProfileController:
    def __init__(self, report_model, user_model: UserModel):
        self.report_model = report_model
        self.user_model = user_model

    async def get_profile(self, user_id: ObjectId) -> ProfileData | None:
        user = await self.user_model.get_by_id(user_id)
        if user is None:
            return None

        games    = await self._get_metric(user_id, ProfileField.GAMES)
        results  = await self._get_metric(user_id, ProfileField.RESULTS)
        accuracy = await self._get_recent_metric(user_id, ProfileField.ACCURACY)
        elo      = await self._get_recent_metric(user_id, ProfileField.ESTIMATED_ELO)
        phases   = await self._get_recent_metric(user_id, ProfileField.PHASES_ACCURACY)
        openings = await self._get_recent_rows(user_id, ProfileField.OPENINGS)

        elo_value = elo.get("estimated_elo")

        return ProfileData(
            username        = user.username,
            total_games     = games.get("games", 0),
            wins            = results.get("wins", 0),
            draws           = results.get("draws", 0),
            losses          = results.get("losses", 0),
            accuracy        = accuracy.get("accuracy"),
            estimated_elo   = int(elo_value) if elo_value is not None else None,
            top_opening     = openings[0]["opening"] if openings else None,
            phases_accuracy = phases.get(
                "phases_accuracy",
                {phase.value: None for phase in Phase},
            ),
        )

    async def _get_rows(self, user_id: ObjectId, metric: ProfileField, start: datetime) -> list[dict]:
        return await self.report_model.get_progress(
            user_id,
            AgentMetric(metric.value),
            start,
            datetime.now(UTC) + timedelta(days=1),
            "UTC",
        )

    async def _get_metric(self, user_id: ObjectId, metric: ProfileField) -> dict:
        rows = await self._get_rows(user_id, metric, ALL_TIME_START)
        return rows[0] if rows else {}

    async def _get_recent_rows(self, user_id: ObjectId, metric: ProfileField) -> list[dict]:
        start = datetime.now(UTC) - timedelta(days=ProfileSetting.RECENT_DAYS)
        return await self._get_rows(user_id, metric, start) or await self._get_rows(user_id, metric, ALL_TIME_START)

    async def _get_recent_metric(self, user_id: ObjectId, metric: ProfileField) -> dict:
        rows = await self._get_recent_rows(user_id, metric)
        return rows[0] if rows else {}
    