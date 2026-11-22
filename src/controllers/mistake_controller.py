import asyncio
import logging

from bson import ObjectId

# from controllers import GameReportController
# from models import 
from models.db_schemas import MistakeDocument

logger = logging.getLogger(__name__)

class MistakeController:
    def __init__(self, mistake_model, report_controller) -> None:
        self.mistake_model = mistake_model
        self.report_controller = report_controller

    async def create_from_review(self, user_id: ObjectId, game_id: ObjectId, pgn: str, user_color: str) -> int:
        try:
            mistakes = [
                MistakeDocument(user_id=user_id, game_id=game_id, **m)
                for m in await asyncio.to_thread(self.report_controller.mistakes, pgn, user_color)
            ]
            return await self.mistake_model.create_many(mistakes)
        except Exception:
            logger.exception("Creating mistakes failed (game %s)", game_id)
            return 0
        