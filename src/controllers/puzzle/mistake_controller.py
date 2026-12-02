from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from bson import ObjectId

from models.db_schemas import MistakeDocument

if TYPE_CHECKING:
    from controllers import GameReportController
    from models import MistakeModel


class MistakeController:
    def __init__(self, mistake_model: MistakeModel, report_controller: GameReportController) -> None:
        self.mistake_model = mistake_model
        self.report_controller = report_controller

    async def create_from_review(self, user_id: ObjectId, game_id: ObjectId, pgn: str, user_color: str) -> list[MistakeDocument]:
        rows = await asyncio.to_thread(self.report_controller.mistakes, pgn, user_color)
        mistakes = [MistakeDocument(user_id=user_id, game_id=game_id, **row) for row in rows]
        return await self.mistake_model.create_many(mistakes)
    