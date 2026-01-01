from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database Configuration
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str
    DB_NAME: str = "travel_price_tracker"

    # Amadeus
    AMADEUS_API_KEY: Optional[str] = None
    AMADEUS_API_SECRET: Optional[str] = None
    AMADEUS_ENV: str = "test"  # "test" or "prod"

    # RapidAPI Google Flights Data (unofficial)
    GOOGLE_FLIGHTS_API_KEY: Optional[str] = None
    GOOGLE_FLIGHTS_API_HOST: str = "google-flights-data.p.rapidapi.com"

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_PREFIX: str = "/api/v1"
    API_RELOAD: bool = True

    # Application
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # Price Management
    PRICE_RETENTION_DAYS: int = 7
    CLEANUP_CRON: str = "0 2 * * *"

    # Web Scraping
    REQUEST_TIMEOUT: int = 30
    USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    # Email Configuration
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    FROM_EMAIL: str = ""
    FROM_NAME: str = "Travel Price Tracker"

    # OpenAI Configuration (PAID)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Google Gemini Configuration (FREE Alternative)
    GOOGLE_API_KEY: str = ""
    GOOGLE_MODEL: str = "gemini-1.5-flash"

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # <-- important: don't crash on extra env keys


@lru_cache()
def get_settings() -> Settings:
    return Settings()
