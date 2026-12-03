"""Shared pytest fixtures."""

import pytest
from fastapi.testclient import TestClient

from policy_brief.config import Settings, get_settings
from policy_brief.main import app


@pytest.fixture
def settings() -> Settings:
    """Settings for tests. `_env_file=None` ignores any local .env so runs are repeatable."""
    return Settings(_env_file=None, environment="test", anthropic_api_key=None)


@pytest.fixture
def client(settings: Settings):
    """A test client whose app uses the `settings` fixture instead of the real environment."""
    app.dependency_overrides[get_settings] = lambda: settings
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
