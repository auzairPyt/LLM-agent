"""
Configuration settings for the agent service.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Configuration
    openai_api_key: str
    openai_model: str = "gpt-4-turbo-preview"
    openai_base_url: Optional[str] = None

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Trigger.dev Configuration
    trigger_api_key: Optional[str] = None
    trigger_api_url: Optional[str] = "https://api.trigger.dev"

    # Agent Configuration
    max_agent_steps: int = 10
    agent_timeout: int = 300  # seconds

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
