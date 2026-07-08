from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_user: str
    app_password_hash: str
    session_secret_key: str
    teamwork_site_url: str
    teamwork_api_key: str
    teamwork_project_id: int
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()