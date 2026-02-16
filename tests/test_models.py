"""Tests for Pydantic models."""

from mcp_container.models.endpoints import Endpoint
from mcp_container.models.stacks import Stack
from mcp_container.models.containers import Container, ContainerStats
from mcp_container.models.images import Image
from mcp_container.models.volumes import Volume
from mcp_container.models.networks import Network
from tests.conftest import (
    SAMPLE_ENDPOINTS,
    SAMPLE_STACKS,
    SAMPLE_CONTAINERS,
    SAMPLE_IMAGES,
    SAMPLE_VOLUMES,
    SAMPLE_NETWORKS,
)


class TestEndpointModel:
    def test_from_api(self):
        ep = Endpoint.from_api(SAMPLE_ENDPOINTS[0])
        assert ep.id == 1
        assert ep.name == "local"
        assert ep.url == "unix:///var/run/docker.sock"

    def test_str(self):
        ep = Endpoint.from_api(SAMPLE_ENDPOINTS[0])
        text = str(ep)
        assert "===" in text
        assert "name: local" in text


class TestStackModel:
    def test_from_api(self):
        s = Stack.from_api(SAMPLE_STACKS[0])
        assert s.id == 1
        assert s.name == "web"
        assert s.endpoint_id == 1

    def test_from_api_with_git(self):
        data = {**SAMPLE_STACKS[0], "GitConfig": {"URL": "https://git.example.com/repo", "ReferenceName": "refs/heads/main", "ConfigFilePath": "docker-compose.yml"}}
        s = Stack.from_api(data)
        assert s.git_config is not None
        assert s.git_config.repo_url == "https://git.example.com/repo"

    def test_str(self):
        s = Stack.from_api(SAMPLE_STACKS[0])
        text = str(s)
        assert "name: web" in text


class TestContainerModel:
    def test_from_api(self):
        c = Container.from_api(SAMPLE_CONTAINERS[0])
        assert c.id == "abc123"
        assert c.name == "web-nginx-1"
        assert c.image == "nginx:latest"
        assert c.state == "running"
        assert c.stack_name == "web"

    def test_str(self):
        c = Container.from_api(SAMPLE_CONTAINERS[0])
        text = str(c)
        assert "name: web-nginx-1" in text
        assert "state: running" in text


class TestContainerStatsModel:
    def test_from_api(self):
        data = {
            "cpu_stats": {"cpu_usage": {"total_usage": 200}, "system_cpu_usage": 1000, "online_cpus": 2},
            "precpu_stats": {"cpu_usage": {"total_usage": 100}, "system_cpu_usage": 500},
            "memory_stats": {"usage": 1048576, "limit": 2097152},
            "networks": {"eth0": {"rx_bytes": 1000, "tx_bytes": 2000}},
        }
        stats = ContainerStats.from_api(data)
        assert stats.memory_usage == 1048576
        assert stats.network_rx == 1000

    def test_str(self):
        stats = ContainerStats(cpu_percent=5.0, memory_usage=1048576, memory_limit=2097152, network_rx=1000, network_tx=2000)
        text = str(stats)
        assert "cpu: 5.0%" in text


class TestImageModel:
    def test_from_api(self):
        img = Image.from_api(SAMPLE_IMAGES[0])
        assert img.id == "sha256:abc"
        assert "nginx:latest" in img.tags
        assert img.size_mb == round(142000000 / (1024 * 1024), 2)

    def test_str(self):
        img = Image.from_api(SAMPLE_IMAGES[0])
        assert "nginx:latest" in str(img)


class TestVolumeModel:
    def test_from_api(self):
        v = Volume.from_api(SAMPLE_VOLUMES["Volumes"][0])
        assert v.name == "data-vol"
        assert v.driver == "local"

    def test_str(self):
        v = Volume.from_api(SAMPLE_VOLUMES["Volumes"][0])
        assert "name: data-vol" in str(v)


class TestNetworkModel:
    def test_from_api(self):
        n = Network.from_api(SAMPLE_NETWORKS[0])
        assert n.id == "net123"
        assert n.name == "bridge"

    def test_str(self):
        n = Network.from_api(SAMPLE_NETWORKS[0])
        assert "name: bridge" in str(n)
