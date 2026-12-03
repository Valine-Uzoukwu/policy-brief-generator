"""FastAPI application: HTTP routes for the policy brief service."""

from typing import Annotated

from fastapi import Depends, FastAPI
from pydantic import BaseModel

from policy_brief import __version__
from policy_brief.config import Settings, get_settings

app = FastAPI(
    title="Policy Brief Generator",
    version=__version__,
    description="Plain-English briefs of federal rules and bills, with cited claims.",
)


class HealthResponse(BaseModel):
    """Body returned by `GET /health`."""

    status: str
    version: str
    environment: str
    model_configured: bool


@app.get("/health", response_model=HealthResponse)
def health(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    """Report that the service is up and how it is configured.

    Args:
        settings: injected by FastAPI from `get_settings`, so tests can swap it.

    Returns:
        Service status, version, environment name, and whether a model API key is set.
        Only a yes/no is returned for the key, never the key itself.
    """
    return HealthResponse(
        status="ok",
        version=__version__,
        environment=settings.environment,
        model_configured=settings.anthropic_api_key is not None,
    )
