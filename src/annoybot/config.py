from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Reads BOT_TOKEN from the environment or from `.env` in the current folder."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    bot_token: SecretStr
    database_url: SecretStr
