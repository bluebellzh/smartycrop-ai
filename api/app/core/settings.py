from pydantic import BaseSettings
import os


class Settings(BaseSettings):
    storage_backend: str = os.getenv("STORAGE_BACKEND", "local")
    local_storage_path: str = os.getenv("LOCAL_STORAGE_PATH", "./storage")
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-this")
    database_url: str = os.getenv(
        "DATABASE_URL", "sqlite+aiosqlite:///./data/iconextractor.db"
    )

    class Config:
        env_file = ".env"


settings = Settings()
