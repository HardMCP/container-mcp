"""Tests for volume tools."""

import pytest
from httpx import Response

from tests.conftest import SAMPLE_VOLUMES


class TestVolumeTools:
    @pytest.mark.asyncio
    async def test_list_volumes(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/volumes").mock(
            return_value=Response(200, json=SAMPLE_VOLUMES)
        )
        result = await client.list_volumes(1)
        assert "Volumes" in result
        await client.close()

    @pytest.mark.asyncio
    async def test_get_volume(self, test_settings, mock_api, client):
        mock_api.get("/endpoints/1/docker/volumes/data-vol").mock(
            return_value=Response(200, json=SAMPLE_VOLUMES["Volumes"][0])
        )
        result = await client.get_volume(1, "data-vol")
        assert result["Name"] == "data-vol"
        await client.close()
