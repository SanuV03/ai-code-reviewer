from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Code Review Assistant"
    VERSION: str = "0.1.0"
    API_PREFIX: str = "/api/v1"
    
    # LLM Settings
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4"

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()