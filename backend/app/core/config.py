from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Messenger MVP"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str
    SECRET_KEY: str
    # Default key for development/testing only. Override in .env for production.
    MESSAGE_ENCRYPTION_KEY: str = "OQ8-9HmhQHkuOFECIoQdvajU1CspWVkun2RvosLH-PE="
    BACKEND_CORS_ORIGINS: str = "*"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Cloudinary settings
    CLOUDINARY_CLOUD_NAME: Optional[str] = None
    CLOUDINARY_API_KEY: Optional[str] = None
    CLOUDINARY_API_SECRET: Optional[str] = None
    CLOUDINARY_UPLOAD_FOLDER: Optional[str] = None
    # Full Cloudinary URL (e.g. cloudinary://key:secret@cloudname)
    CLOUDINARY_URL: Optional[str] = None

    # Gemini settings
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Rate limiting. Values are limit strings understood by slowapi/limits
    # (e.g. "5/minute", "100/hour"). Set RATE_LIMIT_ENABLED=false to disable
    # entirely (used by the test suite).
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_LOGIN: str = "5/minute"
    RATE_LIMIT_REGISTER: str = "5/minute"
    RATE_LIMIT_UPLOAD: str = "30/minute"
    RATE_LIMIT_AI: str = "15/minute"
    # WebSocket per-connection sliding-window limits.
    WS_MESSAGE_RATE_LIMIT: int = 20
    WS_TYPING_RATE_LIMIT: int = 15
    WS_RATE_LIMIT_WINDOW_SECONDS: float = 10.0

    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
