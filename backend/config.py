from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Haroon Communication Patterns"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql://haroon:haroon123@127.0.0.1:5432/communication_patterns"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # RabbitMQ
    RABBITMQ_URL: str = "amqp://haroon:haroon123@localhost:5672/"

    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8080",
        "http://127.0.0.1:8000",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:5500",  # For Live Server
        "*"  # Allow all origins in development
    ]

    # File Upload Settings
    UPLOAD_DIR: str = "uploads"  # Base directory for uploaded files
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB in bytes
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/webp", "image/gif"]
    UPLOAD_SESSION_EXPIRE_MINUTES: int = 60  # Upload session expires in 60 minutes

    # Image Processing Settings
    MAX_IMAGE_WIDTH: int = 1920
    MAX_IMAGE_HEIGHT: int = 1080
    THUMBNAIL_WIDTH: int = 300
    THUMBNAIL_HEIGHT: int = 300
    IMAGE_QUALITY: int = 85  # JPEG quality (0-100)

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()
