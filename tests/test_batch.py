"""Tests for batch export."""

import json

import pytest
from httpx import Response

from mcp_container.tools.batch import export_container_batch
from tests.conftest import SAMPLE_CONTAINERS, TEST_BASE_URL, TEST_API_KEY


@pytest.mark.asyncio
async def test_export_container_batch(test_settings, mock_api):
    mock_api.get("/endpoints/1/docker/containers/json").mock(
        return_value=Response(200, json=SAMPLE_CONTAINERS)
    )

    # Initialize a client in the config registry
    from mcp_container.config import _clients, _load_providers
    from mcp_container.clients.portainer import PortainerClient
    _load_providers.cache_clear()

    path = await export_container_batch(endpoint_id=1, prompt_template="health_check")
    with open(path) as f:
        lines = f.readlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["custom_id"] == "container-abc123"
    assert "health" in entry["params"]["messages"][0]["content"].lower()


@pytest.mark.asyncio
async def test_export_invalid_template(test_settings):
    with pytest.raises(ValueError, match="Unknown template"):
        await export_container_batch(prompt_template="nonexistent")
