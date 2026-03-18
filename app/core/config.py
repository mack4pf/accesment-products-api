from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI Product API"
    DATABASE_URL: str = "sqlite+aiosqlite:///./test.db"
    
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
