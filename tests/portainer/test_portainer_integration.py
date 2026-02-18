"""Integration tests against Portainer CE with docker:dind.

Run with:
  make up-portainer
  make test-portainer
"""

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_list_endpoints(live_client):
    endpoints = await live_client.list_endpoints()
    assert isinstance(endpoints, list)
    assert len(endpoints) >= 1


@pytest.mark.asyncio
async def test_list_containers(live_client):
    containers = await live_client.list_containers(endpoint_id=1)
    assert isinstance(containers, list)


@pytest.mark.asyncio
async def test_list_stacks(live_client):
    stacks = await live_client.list_stacks()
    assert isinstance(stacks, list)


@pytest.mark.asyncio
async def test_list_images(live_client):
    images = await live_client.list_images(endpoint_id=1)
    assert isinstance(images, list)
    assert len(images) >= 1


@pytest.mark.asyncio
async def test_list_networks(live_client):
    networks = await live_client.list_networks(endpoint_id=1)
    assert isinstance(networks, list)
    names = [n["Name"] for n in networks]
    assert "bridge" in names
