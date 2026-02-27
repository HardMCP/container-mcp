"""Portainer CE integration test fixtures.

Requires: docker compose -f tests/portainer/compose.yaml up -d

Portainer CE runs with docker:dind — no host Docker socket needed.
On first run, creates admin user, API token, and Docker endpoint.
"""

import os
import time

import httpx
import pytest
import pytest_asyncio

from hardmcp.config import ProviderConfig
from mcp_container.providers.portainer import PortainerClient

PORTAINER_URL = os.getenv("PORTAINER_TEST_URL", "http://localhost:9000")
ADMIN_USER = "admin"
ADMIN_PASS = "testpassword12345!"


def _wait_for_portainer(timeout: int = 120):
    """Wait for Portainer API to be ready."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = httpx.get(f"{PORTAINER_URL}/api/system/status", timeout=5)
            if r.status_code == 200:
                return
        except httpx.ConnectError:
            pass
        time.sleep(2)
    raise TimeoutError(f"Portainer not ready at {PORTAINER_URL} after {timeout}s")


def _setup_portainer() -> str:
    """Initialize admin user, create endpoint, return API token."""
    _wait_for_portainer()

    # Create admin user (only works on first run)
    r = httpx.post(
        f"{PORTAINER_URL}/api/users/admin/init",
        json={"Username": ADMIN_USER, "Password": ADMIN_PASS},
        timeout=10,
    )
    # 409 = already initialized, that's fine
    if r.status_code not in (200, 409):
        raise RuntimeError(f"Admin init failed: {r.status_code} {r.text}")

    # Get API token
    r = httpx.post(
        f"{PORTAINER_URL}/api/auth",
        json={"Username": ADMIN_USER, "Password": ADMIN_PASS},
        timeout=10,
    )
    r.raise_for_status()
    token = r.json()["jwt"]

    headers = {"Authorization": f"Bearer {token}"}

    # Check if endpoint exists
    r = httpx.get(f"{PORTAINER_URL}/api/endpoints", headers=headers, timeout=10)
    r.raise_for_status()
    if not r.json():
        # Create Docker endpoint pointing to dind
        httpx.post(
            f"{PORTAINER_URL}/api/endpoints",
            headers=headers,
            data={
                "Name": "dind",
                "EndpointCreationType": "1",
                "URL": "tcp://dind:2375",
            },
            timeout=10,
        ).raise_for_status()

    return token


@pytest.fixture(scope="session")
def portainer_token():
    """Session-scoped: initialize Portainer and return API token."""
    return _setup_portainer()


@pytest_asyncio.fixture
async def live_client(portainer_token):
    """PortainerClient connected to the test Portainer CE instance."""
    config = ProviderConfig(provider_type="portainer", base_url=PORTAINER_URL, token=portainer_token)
    c = PortainerClient(config)
    yield c
    await c.close()
