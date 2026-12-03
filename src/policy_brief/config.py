"""Application settings, read from environment variables or a local `.env` file.

Secrets such as API keys live only in the environment, never in the repo. Keeping all
configuration in one typed object means a missing or mistyped variable fails loudly at
startup instead of deep inside a request.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration for the service.

    Each field maps to an environment variable of the same name, case-insensitive
    (for example `anthropic_api_key` reads `ANTHROPIC_API_KEY`).

    Raises:
        pydantic.ValidationError: if a variable is set but cannot be parsed to its type.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "development"
    log_level: str = "INFO"

    # Optional for now so the app and tests run without a key; the model wrapper
    # added in step 2 will require it.
    anthropic_api_key: str | None = None
    model_name: str = "claude-sonnet-5-5"


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings, reading the environment only once.

    Returns:
        The cached `Settings` instance. Tests replace it through FastAPI's
        `dependency_overrides` rather than by changing environment variables.
    """
    return Settings()
