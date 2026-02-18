"""Integration tests for Portainer client against WireMock.

Run: cd tests/wiremock && docker compose up -d && cd ../.. && uv run pytest tests/test_wiremock_portainer.py -v
"""

import pytest
import pytest_asyncio

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]


async def test_list_endpoints(wiremock_client):
    """GET /api/endpoints — list all Portainer endpoints."""
    result = await wiremock_client.list_endpoints()
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]["Name"] == "local"


async def test_get_endpoint(wiremock_client):
    """GET /api/endpoints/1 — get a specific endpoint."""
    result = await wiremock_client.get_endpoint(1)
    assert result["Id"] == 1
    assert result["Name"] == "local"


async def test_list_containers(wiremock_client):
    """GET /api/endpoints/1/docker/containers/json — list Docker containers."""
    result = await wiremock_client.list_containers(1)
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["State"] == "running"


async def test_get_container(wiremock_client):
    """GET /api/endpoints/1/docker/containers/{id}/json — container details."""
    result = await wiremock_client.get_container(1, "abc123def456")
    assert result["Id"] == "abc123def456"


async def test_get_container_logs(wiremock_client):
    """GET /api/endpoints/1/docker/containers/{id}/logs — container log output."""
    result = await wiremock_client.get_container_logs(1, "abc123def456")
    assert "log line 1" in result


async def test_start_container(wiremock_client):
    """POST /api/endpoints/1/docker/containers/{id}/start."""
    await wiremock_client.start_container(1, "abc123def456")


async def test_stop_container(wiremock_client):
    """POST /api/endpoints/1/docker/containers/{id}/stop."""
    await wiremock_client.stop_container(1, "abc123def456")


async def test_restart_container(wiremock_client):
    """POST /api/endpoints/1/docker/containers/{id}/restart."""
    await wiremock_client.restart_container(1, "abc123def456")


async def test_list_stacks(wiremock_client):
    """GET /api/stacks — list all stacks."""
    result = await wiremock_client.list_stacks()
    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]["Name"] == "web"


async def test_get_stack(wiremock_client):
    """GET /api/stacks/1 — stack details."""
    result = await wiremock_client.get_stack(1)
    assert result["Name"] == "web"


async def test_list_images(wiremock_client):
    """GET /api/endpoints/1/docker/images/json — Docker images."""
    result = await wiremock_client.list_images(1)
    assert isinstance(result, list)
    assert len(result) == 1


async def test_list_volumes(wiremock_client):
    """GET /api/endpoints/1/docker/volumes — Docker volumes."""
    result = await wiremock_client.list_volumes(1)
    assert "Volumes" in result


async def test_list_networks(wiremock_client):
    """GET /api/endpoints/1/docker/networks — Docker networks."""
    result = await wiremock_client.list_networks(1)
    assert isinstance(result, list)
    assert result[0]["Name"] == "bridge"
