import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Config(BaseSettings):
    # General
    ENV: str = Field("development", env="ENV")
    DEBUG: bool = Field(False, env="DEBUG")

    # Database
    DATABASE_URL: str = Field(..., env="DATABASE_URL")

    # JWT Auth
    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field("HS256", env="JWT_ALGORITHM")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(60 * 24, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")  # 1 day default

    # Email (for notifications)
    EMAIL_HOST: Optional[str] = Field(None, env="EMAIL_HOST")
    EMAIL_PORT: Optional[int] = Field(587, env="EMAIL_PORT")
    EMAIL_HOST_USER: Optional[str] = Field(None, env="EMAIL_HOST_USER")
    EMAIL_HOST_PASSWORD: Optional[str] = Field(None, env="EMAIL_HOST_PASSWORD")
    EMAIL_USE_TLS: bool = Field(True, env="EMAIL_USE_TLS")
    EMAIL_FROM: Optional[str] = Field(None, env="EMAIL_FROM")
    EMAIL_REPORT_RECIPIENTS: Optional[str] = Field(None, env="EMAIL_REPORT_RECIPIENTS")  # comma-separated

    # CORS
    CORS_ORIGINS: List[str] = Field(["*"], env="CORS_ORIGINS")

    # Dashboard
    DASHBOARD_SECRET: Optional[str] = Field(None, env="DASHBOARD_SECRET")

    # Other external APIs or settings can be added here

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Singleton config instance
config = Config()
