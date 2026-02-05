from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    google_api_key: str
    openai_api_key: Optional[str] = None  # For embeddings in RAG
    database_url: str = "sqlite:///./hr_buddy.db"
    redis_url: str = "redis://localhost:6379"
    debug: bool = True
    
    class Config:
        env_file = ".env"

settings = Settings()