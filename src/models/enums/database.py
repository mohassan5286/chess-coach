from enum import Enum


class Database(Enum):
    COLLECTION_USERS = "users"
    COLLECTION_SESSIONS = "sessions"
    COLLECTION_GAME_REPORTS = "game_reports"
    COLLECTION_GAME_REVIEWS = "game_reviews"
    COLLECTION_MISTAKES = "mistakes"
    COLLECTION_PUZZLES = "puzzles"
    COLLECTION_PUZZLE_ATTEMPTS = "puzzle_attempts"
    