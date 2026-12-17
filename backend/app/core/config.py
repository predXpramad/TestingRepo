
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

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        env_file_depth=10,
        extra='ignore'
    )

settings = Settings()