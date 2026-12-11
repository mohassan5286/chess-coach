from urllib.parse import quote_plus

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    APP_NAME: str = "Chess Coach"
    APP_VERSION: str = "1.0.0"
    STOCKFISH_PATH: str = "/usr/games/stockfish"

    MONGO_USERNAME: str = "admin"
    MONGO_PASSWORD: SecretStr = SecretStr("admin")
    MONGO_HOST: str = "localhost"
    MONGO_PORT: int = 27017
    DATABASE_NAME: str = "chess-coach"

    SESSION_COOKIE_NAME: str = "session_id"
    COOKIE_SECURE: bool = False

    LLM_PROVIDER: str = "cohere"
    COHERE_API_KEY: str  # required: no default
    OPENROUTER_API_KEY: str  # required: no default

    QDRANT_URL: str = "http://localhost:6333"

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def DATABASE_URL(self) -> str:
        user = quote_plus(self.MONGO_USERNAME)
        password = quote_plus(self.MONGO_PASSWORD.get_secret_value())
        return f"mongodb://{user}:{password}@{self.MONGO_HOST}:{self.MONGO_PORT}/?authSource=admin"

    @property
    def ALLOWED_ORIGINS(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


def get_settings() -> Settings:
    return Settings()
    