from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import quote_plus

from dotenv import load_dotenv
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(default="CommerceMind AI", alias="APP_NAME")
    app_env: Literal["development", "testing", "staging", "production"] = Field(
        default="development",
        alias="APP_ENV",
    )
    app_debug: bool = Field(default=False, alias="APP_DEBUG")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        alias="LOG_LEVEL",
    )

    flask_secret_key: SecretStr = Field(default=SecretStr("change-me"), alias="FLASK_SECRET_KEY")

    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=3306, alias="DB_PORT")
    db_user: str = Field(default="root", alias="DB_USER")
    db_password: SecretStr = Field(default=SecretStr(""), alias="DB_PASSWORD")
    db_name: str = Field(default="commercemind", alias="DB_NAME")

    gemini_api_key: SecretStr = Field(default=SecretStr(""), alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-1.5-flash", alias="GEMINI_MODEL")
    gemini_embedding_model: str = Field(
        default="models/text-embedding-004",
        alias="GEMINI_EMBEDDING_MODEL",
    )

    chroma_persist_directory: Path = Field(
        default=BASE_DIR / "src" / "rag" / "vector_store" / "chroma",
        alias="CHROMA_PERSIST_DIRECTORY",
    )
    chroma_collection_name: str = Field(
        default="commercemind_products",
        alias="CHROMA_COLLECTION_NAME",
    )

    model_registry_path: Path = Field(
        default=BASE_DIR / "src" / "models" / "ml" / "artifacts",
        alias="MODEL_REGISTRY_PATH",
    )

    recommendation_cache_ttl_seconds: int = Field(
        default=900,
        alias="RECOMMENDATION_CACHE_TTL_SECONDS",
    )
    trending_window_days: int = Field(default=7, alias="TRENDING_WINDOW_DAYS")
    max_recommendations_per_section: int = Field(
        default=12,
        alias="MAX_RECOMMENDATIONS_PER_SECTION",
    )

    @property
    def database_url(self) -> str:
        password = quote_plus(self.db_password.get_secret_value())
        return f"mysql+pymysql://{self.db_user}:{password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
