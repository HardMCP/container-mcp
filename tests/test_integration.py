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
async def client():
    c = PortainerClient()
    yield c
    await c.close()


@pytest.mark.asyncio
async def test_list_endpoints(client):
    endpoints = await client.list_endpoints()
    assert isinstance(endpoints, list)
    assert len(endpoints) >= 1
    assert endpoints[0]["Name"] == "local"


@pytest.mark.asyncio
async def test_get_endpoint(client):
    ep = await client.get_endpoint(1)
    assert ep["Id"] == 1
    assert ep["Name"] == "local"


@pytest.mark.asyncio
async def test_list_containers(client):
    containers = await client.list_containers(endpoint_id=1)
    assert isinstance(containers, list)
    # Should at least see portainer itself
    names = [c["Names"][0] for c in containers]
    assert any("portainer" in n for n in names)


@pytest.mark.asyncio
async def test_get_container_logs(client):
    containers = await client.list_containers(endpoint_id=1)
    portainer_container = [c for c in containers if "portainer" in c["Names"][0]][0]
    logs = await client.get_container_logs(
        endpoint_id=1,
        container_id=portainer_container["Id"],
        tail="10",
    )
    assert isinstance(logs, str)
    assert len(logs) > 0


@pytest.mark.asyncio
async def test_create_and_manage_stack(client):
    """Test full stack lifecycle: create → get → stop → start."""
    # Clean up any leftover stack from previous runs
    stacks = await client.list_stacks()
    for s in stacks:
        if s["Name"] == "test-integration-stack":
            # Stop first if running, then delete via raw HTTP
            try:
                await client.stop_stack(s["Id"], endpoint_id=1)
            except Exception:
                pass
            await client._http.delete(f"/stacks/{s['Id']}?endpointId=1")

    compose = """
services:
  hello:
    image: alpine:latest
    command: ["sleep", "3600"]
"""
    # Create
    stack = await client.create_stack_string(
        endpoint_id=1,
        name="test-integration-stack",
        stack_file_content=compose,
    )
    stack_id = stack["Id"]
    assert stack["Name"] == "test-integration-stack"

    # Get
    fetched = await client.get_stack(stack_id)
    assert fetched["Id"] == stack_id

    # Get file
    sf = await client.get_stack_file(stack_id)
    assert "alpine" in sf.get("StackFileContent", "")

    # Stop
    await client.stop_stack(stack_id, endpoint_id=1)

    # Start
    await client.start_stack(stack_id, endpoint_id=1)

    # List stacks
    stacks = await client.list_stacks()
    assert any(s["Name"] == "test-integration-stack" for s in stacks)


@pytest.mark.asyncio
async def test_list_images(client):
    images = await client.list_images(endpoint_id=1)
    assert isinstance(images, list)
    assert len(images) >= 1


@pytest.mark.asyncio
async def test_list_volumes(client):
    vols = await client.list_volumes(endpoint_id=1)
    assert "Volumes" in vols


@pytest.mark.asyncio
async def test_list_networks(client):
    networks = await client.list_networks(endpoint_id=1)
    assert isinstance(networks, list)
    # Docker always has bridge, host, none
    names = [n["Name"] for n in networks]
    assert "bridge" in names


@pytest.mark.asyncio
async def test_container_stats(client):
    containers = await client.list_containers(endpoint_id=1)
    running = [c for c in containers if c["State"] == "running"]
    if running:
        stats = await client.get_container_stats(endpoint_id=1, container_id=running[0]["Id"])
        assert isinstance(stats, dict)


@pytest.mark.asyncio
async def test_secret_not_in_repr(client):
    """Verify API key isn't leaked in string representation."""
    from mcp_container.config import get_settings
    settings = get_settings()
    assert "ptr_" not in str(settings)
    assert "ptr_" not in repr(settings)
