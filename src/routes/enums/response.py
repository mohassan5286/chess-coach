from enum import Enum


class Response(Enum):
    GAME_REVIEW_SUCCESS = "game_review_success"
    GAME_REVIEW_FAILED  = "game_review_failed"
    GAME_REVIEW_EXISTS  = "game_review_exists"
    