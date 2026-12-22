"""Module import for base settings"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Class for Base settings"""

    app_name: str = "BidLive"
    app_version: str = "v0.1"

    model_config = SettingsConfigDict(env_file=".env")
