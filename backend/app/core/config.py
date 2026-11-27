
import json
from typing import List, Union

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables
    and .env files.
    """

    # Project information
    PROJECT_NAME: str = "AirAware AI"
    VERSION: str = "0.1.0"

    # API configuration
    API_V1_STR: str = "/api/v1"

    # Application environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server configuration
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # External Air Quality API (Open-Meteo)
    OPEN_METEO_AIR_QUALITY_URL: str = (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
    )
    AIR_QUALITY_TIMEOUT_SECONDS: float = 10.0

    # Gemini AI configuration
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.6-flash"
    GEMINI_TIMEOUT_SECONDS: float = 10.0

    # CORS configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # Impact Tracker configuration
    SQLITE_DB_PATH: str = "backend/data/airaware_tracker.db"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(
        cls, value: Union[str, List[str]]
    ) -> List[str]:

        if isinstance(value, str):
            if value.startswith("[") and value.endswith("]"):
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    pass

            return [
                origin.strip()
                for origin in value.split(",")
                if origin.strip()
            ]

        if isinstance(value, list):
            return value

        return []

    # Environment configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# Create application settings
settings = Settings()
