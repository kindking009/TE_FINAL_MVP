import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

# Определение корня проекта для Docker и локального запуска
BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    # --- ПРОЕКТ ---
    PROJECT_NAME: str = "AI Resume Screening MVP"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # --- БАЗА ДАННЫХ ---
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    # В Docker это поле заменится на 'db' через docker-compose.yml
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "localhost")
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "hr_mvp_db"

    # --- КЛЮЧИ ИИ ---
    MISTRAL_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None

    # --- ПУТИ ---
    STORAGE_DIR: Path = BASE_DIR / "storage"
    UPLOAD_DIR: Path = STORAGE_DIR / "uploads"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://"
            f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

settings = Settings()

# Гарантируем наличие папок для загрузки резюме
settings.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)