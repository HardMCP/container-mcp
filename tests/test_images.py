"""Tests for image tools."""

import pytest
from httpx import Response

from mcp_container.clients import PortainerClient
from tests.conftest import SAMPLE_IMAGES


@pytest.fixture
def client():
    return PortainerClient(base_url="http://localhost:9000", api_key="test-key")


class TestImageTools:
    @pytest.mark.asyncio
    async def test_list_images(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/images/json").mock(
            return_value=Response(200, json=SAMPLE_IMAGES)
        )
        result = await client.list_images(1)
        assert len(result) == 1
        await client.close()

    @pytest.mark.asyncio
    async def test_get_image(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/images/sha256:abc/json").mock(
            return_value=Response(200, json=SAMPLE_IMAGES[0])
        )
        result = await client.get_image(1, "sha256:abc")
        assert result["Id"] == "sha256:abc"
        await client.close()
