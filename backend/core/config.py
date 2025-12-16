import os
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Allow extra fields for security variables that are read via os.getenv()
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"  # Allow extra environment variables
    )
    
    API_PREFIX: str = "/api"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./databse.db"
    ALLOWED_ORIGINS: str = ""
    OPENAI_API_KEY: str = ""

    def __init__(self, **values):
        super().__init__(**values)
        if not self.DEBUG and not self.DATABASE_URL.startswith("sqlite"):
            db_user = os.getenv("DB_USER")
            db_password = os.getenv("DB_PASSWORD")
            db_host = os.getenv("DB_HOST")
            db_port = os.getenv("DB_PORT")
            db_name = os.getenv("DB_NAME")
            if all([db_user, db_password, db_host, db_port, db_name]):
                self.DATABASE_URL = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    @field_validator("ALLOWED_ORIGINS")
    @classmethod
    def parse_allowed_origins(cls, v: str) -> List[str]:
        return v.split(",") if v else []


settings = Settings()
