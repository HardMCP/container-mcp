"""Shared test fixtures for mcp-container.

Unit tests use respx mocks (no server needed).
Integration tests use WireMock containers (docker compose up).
"""

import os

import pytest
import respx

from mcp_container.config import _load_providers, _clients
from mcp_container.clients.portainer import PortainerClient

# --- Test constants ---

TEST_API_KEY = "test-api-key-secret"
TEST_BASE_URL = "http://localhost:9000"
TEST_API_BASE = f"{TEST_BASE_URL}/api"

# WireMock URL (matches compose.yaml)
WIREMOCK_URL = os.getenv("WIREMOCK_URL", "http://localhost:8180")


@pytest.fixture(autouse=True)
def reset_client():
    """Reset cached clients between tests."""
    _clients.clear()
    _load_providers.cache_clear()
    yield
    _clients.clear()
    _load_providers.cache_clear()


@pytest.fixture
def test_settings(monkeypatch):
    """Provide test settings with dummy values."""
    monkeypatch.setenv("CONTAINER_PROVIDER__DEFAULT__TYPE", "portainer")
    monkeypatch.setenv("CONTAINER_PROVIDER__DEFAULT__URL", TEST_BASE_URL)
    monkeypatch.setenv("CONTAINER_PROVIDER__DEFAULT__TOKEN", TEST_API_KEY)
    monkeypatch.setenv("CONTAINER_PROVIDER__DEFAULT__GIT_USERNAME", "")
    monkeypatch.setenv("CONTAINER_PROVIDER__DEFAULT__GIT_TOKEN_REPO_READ", "")


@pytest.fixture
def mock_api():
    """Provide a respx mock router scoped to the Portainer API base."""
    with respx.mock(base_url=TEST_API_BASE) as r:
        yield r


@pytest.fixture
def client():
    """PortainerClient for unit tests (respx-mocked)."""
    return PortainerClient(
        config={"url": TEST_BASE_URL, "token": TEST_API_KEY},
        name="test",
    )


import pytest_asyncio


@pytest_asyncio.fixture
async def wiremock_client():
    """PortainerClient pointed at WireMock (requires docker compose up)."""
    c = PortainerClient(
        config={"url": WIREMOCK_URL, "token": TEST_API_KEY},
        name="wiremock",
    )
    yield c
    await c.close()


# --- Sample response data ---

SAMPLE_ENDPOINTS = [
    {"Id": 1, "Name": "local", "Type": 1, "URL": "unix:///var/run/docker.sock", "Status": 1},
    {"Id": 2, "Name": "remote", "Type": 1, "URL": "tcp://10.0.0.5:2375", "Status": 1},
]

SAMPLE_STACKS = [
    {"Id": 1, "Name": "web", "Type": 2, "EndpointId": 1, "Status": 1, "GitConfig": {"URL": "https://gitlab.example.com/group/repo.git", "ReferenceName": "main", "ConfigFilePath": "compose.yaml"}},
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
