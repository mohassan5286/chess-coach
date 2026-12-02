from importlib import import_module

_EXPORTS = {
    "BaseModel": "models.base_model",
    "UserModel": "models.auth",
    "SessionModel": "models.auth",
    "GameReportModel": "models.game_review",
    "GameReviewModel": "models.game_review",
    "MistakeModel": "models.puzzle",
    "PuzzleAttemptModel": "models.puzzle",
    "PuzzleModel": "models.puzzle",
    "PuzzleVectorModel": "models.puzzle",
}


def __getattr__(name: str):
    if name in _EXPORTS:
        return getattr(import_module(_EXPORTS[name]), name)
    raise AttributeError(f"module 'models' has no attribute {name!r}")
