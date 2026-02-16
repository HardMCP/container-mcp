"""Tests for network tools."""

import pytest
from httpx import Response

from mcp_container.clients import PortainerClient
from tests.conftest import SAMPLE_NETWORKS


@pytest.fixture
def client():
    return PortainerClient(base_url="http://localhost:9000", api_key="test-key")


class TestNetworkTools:
    @pytest.mark.asyncio
    async def test_list_networks(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/networks").mock(
            return_value=Response(200, json=SAMPLE_NETWORKS)
        )
        result = await client.list_networks(1)
        assert len(result) == 1
        await client.close()

    @pytest.mark.asyncio
    async def test_get_network(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/networks/net123").mock(
            return_value=Response(200, json=SAMPLE_NETWORKS[0])
        )
        result = await client.get_network(1, "net123")
        assert result["Name"] == "bridge"
        await client.close()
