"""Integration tests for PortainerClient against Prism mock.

Run with: uv run pytest tests/test_portainer.py -m integration
Requires: docker compose -f tests/docker-compose.yml up -d
"""

import pytest

from mcp_container.models import (
    Endpoint, Stack, Container, ContainerStats, Image, Volume, Network,
)

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

# Use endpoint_id=1 and container_id/stack_id as strings/ints Prism will accept


class TestEndpoints:
    async def test_list_endpoints(self, client):
        result = await client.list_endpoints()
        assert isinstance(result, list)
        if result:
            ep = Endpoint.from_api(result[0])
            assert ep.id is not None
            assert isinstance(ep.name, str)

    async def test_get_endpoint(self, client):
        result = await client.get_endpoint(1)
        assert isinstance(result, dict)
        ep = Endpoint.from_api(result)
        assert ep.id is not None


class TestStacks:
    async def test_list_stacks(self, client):
        result = await client.list_stacks()
        assert isinstance(result, list)
        if result:
            stack = Stack.from_api(result[0])
            assert stack.id is not None
            assert isinstance(stack.name, str)

    async def test_get_stack(self, client):
        result = await client.get_stack(1)
        assert isinstance(result, dict)
        stack = Stack.from_api(result)
        assert stack.id is not None

    async def test_get_stack_file(self, client):
        result = await client.get_stack_file(1)
        assert isinstance(result, dict)

    async def test_create_stack_string(self, client):
        result = await client.create_stack_string(
            endpoint_id=1,
            name="test-stack",
            stack_file_content="version: '3'\nservices:\n  web:\n    image: nginx",
        )
        assert isinstance(result, dict)

    async def test_create_stack_git(self, client):
        result = await client.create_stack_git(
            endpoint_id=1,
            name="test-git-stack",
            repository_url="https://github.com/example/repo",
        )
        assert isinstance(result, dict)

    async def test_start_stack(self, client):
        result = await client.start_stack(1, endpoint_id=1)
        assert isinstance(result, dict)

    async def test_stop_stack(self, client):
        result = await client.stop_stack(1, endpoint_id=1)
        assert isinstance(result, dict)


class TestContainers:
    async def test_list_containers(self, client):
        result = await client.list_containers(endpoint_id=1)
        assert isinstance(result, list)
        if result:
            container = Container.from_api(result[0])
            assert container.id is not None
            assert isinstance(container.name, str)
            assert isinstance(container.state, str)

    async def test_list_containers_with_filters(self, client):
        result = await client.list_containers(
            endpoint_id=1,
            filters={"status": ["running"]},
        )
        assert isinstance(result, list)

    async def test_get_container(self, client):
        result = await client.get_container(endpoint_id=1, container_id="abc123")
        assert isinstance(result, dict)

    async def test_get_container_logs(self, client):
        result = await client.get_container_logs(
            endpoint_id=1, container_id="abc123", tail="50",
        )
        assert isinstance(result, str)

    async def test_start_container(self, client):
        # Returns None on success
        await client.start_container(endpoint_id=1, container_id="abc123")

    async def test_stop_container(self, client):
        await client.stop_container(endpoint_id=1, container_id="abc123")

    async def test_restart_container(self, client):
        await client.restart_container(endpoint_id=1, container_id="abc123")

    async def test_get_container_stats(self, client):
        result = await client.get_container_stats(endpoint_id=1, container_id="abc123")
        assert isinstance(result, dict)
        stats = ContainerStats.from_api(result)
        assert isinstance(stats.cpu_percent, float)


class TestImages:
    async def test_list_images(self, client):
        result = await client.list_images(endpoint_id=1)
        assert isinstance(result, list)
        if result:
            img = Image.from_api(result[0])
            assert img.id is not None

    async def test_get_image(self, client):
        result = await client.get_image(endpoint_id=1, image_id="sha256:abc123")
        assert isinstance(result, dict)


class TestVolumes:
    async def test_list_volumes(self, client):
        result = await client.list_volumes(endpoint_id=1)
        assert isinstance(result, dict)
        if "Volumes" in result and result["Volumes"]:
            vol = Volume.from_api(result["Volumes"][0])
            assert isinstance(vol.name, str)

    async def test_get_volume(self, client):
        result = await client.get_volume(endpoint_id=1, volume_name="my-volume")
        assert isinstance(result, dict)


class TestNetworks:
    async def test_list_networks(self, client):
        result = await client.list_networks(endpoint_id=1)
        assert isinstance(result, list)
        if result:
            net = Network.from_api(result[0])
            assert net.id is not None
            assert isinstance(net.name, str)

    async def test_get_network(self, client):
        result = await client.get_network(endpoint_id=1, network_id="abc123")
        assert isinstance(result, dict)
