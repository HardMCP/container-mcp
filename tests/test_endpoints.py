"""Tests for endpoint tools."""

import pytest
from httpx import Response

from tests.conftest import SAMPLE_ENDPOINTS


class TestEndpointTools:
    @pytest.mark.asyncio
    async def test_list_endpoints(self, test_settings, mock_api, client):
        mock_api.get("/endpoints").mock(return_value=Response(200, json=SAMPLE_ENDPOINTS))
        result = await client.list_endpoints()
        assert len(result) == 2
        assert result[0]["Name"] == "local"
        await client.close()

    @pytest.mark.asyncio
    async def test_get_endpoint(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1").mock(return_value=Response(200, json=SAMPLE_ENDPOINTS[0]))
        result = await client.get_endpoint(1)
        assert result["Id"] == 1
        await client.close()
