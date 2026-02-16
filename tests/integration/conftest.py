"""Fixtures for Portainer Prism mock integration tests."""

import pytest
import httpx

from mcp_container.clients.portainer import PortainerClient

PRISM_URL = "http://localhost:4030"


@pytest.fixture
def portainer_client():
    """PortainerClient pointed at Prism mock on port 4030."""
    client = PortainerClient(
        config={"url": PRISM_URL, "token": "test-api-key"},
        name="prism-mock",
    )
    yield client


@pytest.fixture
async def client(portainer_client):
    """Async-ready alias with cleanup."""
    yield portainer_client
    await portainer_client.close()


@pytest.fixture(scope="session", autouse=True)
def prism_health_check():
    """Verify Prism is running before tests start."""
    try:
        resp = httpx.get(f"{PRISM_URL}/api/endpoints", headers={"X-API-Key": "test"}, timeout=5)
        return True
    except httpx.ConnectError:
        pytest.skip("Prism mock not running on port 4030 — run: docker compose -f tests/docker-compose.yml up -d")
