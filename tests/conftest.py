"""Shared test fixtures for mcp-container."""

import pytest
import respx
from httpx import Response

from mcp_container.config import Settings, get_settings
import mcp_container.clients.portainer as portainer_mod

# --- Test constants ---

TEST_API_KEY = "test-api-key-secret"
TEST_BASE_URL = "http://localhost:9000"
TEST_API_BASE = f"{TEST_BASE_URL}/api"


@pytest.fixture(autouse=True)
def reset_client():
    """Reset the singleton client between tests."""
    portainer_mod._client = None
    get_settings.cache_clear()
    yield
    portainer_mod._client = None
    get_settings.cache_clear()


@pytest.fixture
def test_settings(monkeypatch):
    """Provide test settings with dummy values."""
    monkeypatch.setenv("PORTAINER_API_KEY", TEST_API_KEY)
    monkeypatch.setenv("PORTAINER_BASE_URL", TEST_BASE_URL)
    monkeypatch.setenv("PORTAINER_GIT_USERNAME", "")
    monkeypatch.setenv("PORTAINER_GIT_TOKEN", "")
    return Settings(
        api_key=TEST_API_KEY,  # type: ignore
        base_url=TEST_BASE_URL,
    )


@pytest.fixture
def mock_api():
    """Provide a respx mock router scoped to the Portainer API base."""
    with respx.mock(base_url=TEST_API_BASE) as r:
        yield r


# --- Sample response data ---

SAMPLE_ENDPOINTS = [
    {"Id": 1, "Name": "local", "Type": 1, "URL": "unix:///var/run/docker.sock", "Status": 1},
    {"Id": 2, "Name": "remote", "Type": 1, "URL": "tcp://10.0.0.5:2375", "Status": 1},
]

SAMPLE_STACKS = [
    {"Id": 1, "Name": "web", "Type": 2, "EndpointId": 1, "Status": 1},
    {"Id": 2, "Name": "monitoring", "Type": 2, "EndpointId": 2, "Status": 1},
]

SAMPLE_CONTAINERS = [
    {
        "Id": "abc123",
        "Names": ["/web-nginx-1"],
        "Image": "nginx:latest",
        "State": "running",
        "Status": "Up 2 hours",
        "Labels": {"com.docker.compose.project": "web"},
    },
]

SAMPLE_IMAGES = [
    {"Id": "sha256:abc", "RepoTags": ["nginx:latest"], "Size": 142000000},
]

SAMPLE_VOLUMES = {
    "Volumes": [
        {"Name": "data-vol", "Driver": "local", "Mountpoint": "/var/lib/docker/volumes/data-vol/_data"},
    ],
    "Warnings": None,
}

SAMPLE_NETWORKS = [
    {"Id": "net123", "Name": "bridge", "Driver": "bridge", "Scope": "local"},
]
