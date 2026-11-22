from urllib.parse import quote_plus

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    APP_NAME: str
    APP_VERSION: str
    STOCKFISH_PATH: str

    MONGO_USERNAME: str
    MONGO_PASSWORD: SecretStr
    MONGO_HOST: str = "localhost"
    MONGO_PORT: int = 27017
    DATABASE_NAME: str

    SESSION_COOKIE_NAME: str = "session_id"
    COOKIE_MAX_AGE: int = 60 * 60 * 24 * 365
    COOKIE_SECURE: bool = False

    LLM_PROVIDER: str
    COHERE_API_KEY: str
    OPENROUTER_API_KEY: str

    QDRANT_URL: str

    @property
    def DATABASE_URL(self) -> str:
        user = quote_plus(self.MONGO_USERNAME)
        password = quote_plus(self.MONGO_PASSWORD.get_secret_value())
        return f"mongodb://{user}:{password}@{self.MONGO_HOST}:{self.MONGO_PORT}/?authSource=admin"


def get_settings() -> Settings:
    return Settings()
