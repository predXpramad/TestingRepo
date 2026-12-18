
# * Load .env variables (DB_URL, JWT_SECRET, EXPIRE_MINS)

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    jwt_secret_key:str
    cookie_name: str
    cookie_samesite: Literal["lax", "strict", "none"] = "lax"
    cookie_secure: bool = False
    jwt_algorithm: str="HS256"
    jwt_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    expected_portal_source: str = "Web-Client"
    assessment_client_header: str = "Intern-Portal-v1"

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        env_file_depth=10,
        extra='ignore'
    )

settings = Settings()