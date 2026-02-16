"""Live integration tests against Portainer CE test instance.

Run with: PORTAINER_API_KEY=... PORTAINER_BASE_URL=http://portainer-test:9000 uv run pytest tests/test_integration.py -v
"""

import os
import pytest
import pytest_asyncio

# Skip entire module if no live env
pytestmark = pytest.mark.skipif(
    not os.environ.get("PORTAINER_API_KEY"),
    reason="Set PORTAINER_API_KEY to run live integration tests",
)

from mcp_container.clients.portainer import PortainerClient


@pytest_asyncio.fixture
async def live_client():
    c = PortainerClient(
        config={
            "url": os.environ.get("PORTAINER_BASE_URL", "http://localhost:9000"),
            "token": os.environ.get("PORTAINER_API_KEY", ""),
        },
        name="live",
    )
    yield c
    await c.close()


@pytest.mark.asyncio
async def test_list_endpoints(live_client):
    endpoints = await live_client.list_endpoints()
    assert isinstance(endpoints, list)
    assert len(endpoints) >= 1


@pytest.mark.asyncio
async def test_list_containers(live_client):
    containers = await live_client.list_containers(endpoint_id=1)
    assert isinstance(containers, list)


@pytest.mark.asyncio
async def test_list_stacks(live_client):
    stacks = await live_client.list_stacks()
    assert isinstance(stacks, list)


@pytest.mark.asyncio
async def test_list_images(live_client):
    images = await live_client.list_images(endpoint_id=1)
    assert isinstance(images, list)
    assert len(images) >= 1


@pytest.mark.asyncio
async def test_list_networks(live_client):
    networks = await live_client.list_networks(endpoint_id=1)
    assert isinstance(networks, list)
    names = [n["Name"] for n in networks]
    assert "bridge" in names
