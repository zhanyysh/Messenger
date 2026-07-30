import os

import pytest

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test_runtime.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

from app.api import deps
from app.core.config import settings
from app.core.rate_limit import limiter
from app.main import app
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture()
async def api_client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[deps.get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_login_is_rate_limited(api_client):
    """After the configured number of attempts the limiter returns HTTP 429."""
    client = api_client

    # The suite disables rate limiting globally; turn it on just for this test.
    original_enabled = limiter.enabled
    limiter.enabled = True

    # A fixed X-Forwarded-For value gives this test its own limiter bucket,
    # independent of any other request in the run.
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Forwarded-For": "203.0.113.77",
    }

    allowed = int(settings.RATE_LIMIT_LOGIN.split("/")[0])

    try:
        statuses = []
        for _ in range(allowed + 2):
            response = await client.post(
                "/api/v1/login/access-token",
                data={"username": "nobody@example.com", "password": "wrong"},
                headers=headers,
            )
            statuses.append(response.status_code)
    finally:
        limiter.enabled = original_enabled

    # The first `allowed` attempts are processed (bad creds -> 400),
    # everything after is throttled with 429.
    assert statuses[:allowed] == [400] * allowed
    assert 429 in statuses[allowed:]
