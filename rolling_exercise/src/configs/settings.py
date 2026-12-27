from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApiSettings(BaseSettings):
    model_config = SettingsConfigDict(frozen=True, env_file=".env")

    log_file_path: Path
    database_url: str
    alert_aqi_threshold: float = Field(ge=0)
    api_host: str
    api_port: int = Field(gt=0)
    max_request_body_size_bytes: int = Field(gt=0)
    default_best_cities_count: int = Field(gt=0)
