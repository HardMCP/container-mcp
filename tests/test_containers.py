"""Tests for container tools."""

import pytest
from httpx import Response

from mcp_container.clients import PortainerClient
from tests.conftest import SAMPLE_CONTAINERS


@pytest.fixture
def client():
    return PortainerClient(base_url="http://localhost:9000", api_key="test-key")


class TestContainerTools:
    @pytest.mark.asyncio
    async def test_list_containers(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/containers/json").mock(
            return_value=Response(200, json=SAMPLE_CONTAINERS)
        )
        result = await client.list_containers(1)
        assert len(result) == 1
        assert result[0]["State"] == "running"
        await client.close()

    @pytest.mark.asyncio
    async def test_get_container(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/containers/abc123/json").mock(
            return_value=Response(200, json=SAMPLE_CONTAINERS[0])
        )
        result = await client.get_container(1, "abc123")
        assert result["Id"] == "abc123"
        await client.close()

    @pytest.mark.asyncio
    async def test_get_container_logs(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/containers/abc123/logs").mock(
            return_value=Response(200, text="2024-01-01 log line 1\n2024-01-01 log line 2\n")
        )
        result = await client.get_container_logs(1, "abc123")
        assert "log line 1" in result
        await client.close()

    @pytest.mark.asyncio
    async def test_start_container(self, test_settings, mock_api, client):
        mock_api.post("/endpoints/1/docker/containers/abc123/start").mock(
            return_value=Response(204)
        )
        await client.start_container(1, "abc123")
        await client.close()

    @pytest.mark.asyncio
    async def test_stop_container(self, test_settings, mock_api, client):
        mock_api.post("/endpoints/1/docker/containers/abc123/stop").mock(
            return_value=Response(204)
        )
        await client.stop_container(1, "abc123")
        await client.close()

    @pytest.mark.asyncio
    async def test_restart_container(self, test_settings, mock_api, client):
        mock_api.post("/endpoints/1/docker/containers/abc123/restart").mock(
            return_value=Response(204)
        )
        await client.restart_container(1, "abc123")
        await client.close()

    @pytest.mark.asyncio
    async def test_get_container_stats(self, test_settings, mock_api, client):
        stats = {"cpu_stats": {}, "memory_stats": {"usage": 1024}, "networks": {}}
        mock_api.get("/endpoints/1/docker/containers/abc123/stats").mock(
            return_value=Response(200, json=stats)
        )
        result = await client.get_container_stats(1, "abc123")
        assert "memory_stats" in result
        await client.close()
