"""Tests for stack tools."""

import pytest
from httpx import Response

from mcp_container.clients import PortainerClient
from tests.conftest import SAMPLE_STACKS


@pytest.fixture
def client():
    return PortainerClient(base_url="http://localhost:9000", api_key="test-key")


class TestStackTools:
    @pytest.mark.asyncio
    async def test_list_stacks(self, test_settings, mock_api, client):
        mock_api.get("/stacks").mock(return_value=Response(200, json=SAMPLE_STACKS))
        result = await client.list_stacks()
        assert len(result) == 2
        await client.close()

    @pytest.mark.asyncio
    async def test_get_stack(self, test_settings, mock_api, client):
        mock_api.get("/stacks/1").mock(return_value=Response(200, json=SAMPLE_STACKS[0]))
        result = await client.get_stack(1)
        assert result["Name"] == "web"
        await client.close()

    @pytest.mark.asyncio
    async def test_get_stack_file(self, test_settings, mock_api, client):
        mock_api.get("/stacks/1/file").mock(
            return_value=Response(200, json={"StackFileContent": "version: '3'\nservices:\n  web:\n    image: nginx"})
        )
        result = await client.get_stack_file(1)
        assert "StackFileContent" in result
        await client.close()

    @pytest.mark.asyncio
    async def test_create_stack_string(self, test_settings, mock_api, client):
        mock_api.post(url__regex=r"/stacks/create/standalone/string.*").mock(
            return_value=Response(200, json={"Id": 3, "Name": "new-stack"})
        )
        result = await client.create_stack_string(1, "new-stack", "version: '3'")
        assert result["Name"] == "new-stack"
        await client.close()

    @pytest.mark.asyncio
    async def test_create_stack_git(self, test_settings, mock_api, client):
        mock_api.post(url__regex=r"/stacks/create/standalone/repository.*").mock(
            return_value=Response(200, json={"Id": 4, "Name": "git-stack"})
        )
        result = await client.create_stack_git(
            1, "git-stack", "https://gitlab.example.com/group/repo.git"
        )
        assert result["Name"] == "git-stack"
        await client.close()

    @pytest.mark.asyncio
    async def test_create_stack_git_sends_auth(self, test_settings, mock_api, client, monkeypatch):
        """When git credentials are configured, they're sent in the request body."""
        monkeypatch.setenv("PORTAINER_GIT_USERNAME", "deploy-bot")
        monkeypatch.setenv("PORTAINER_GIT_TOKEN", "glpat-secret")
        from mcp_container.config import get_settings
        get_settings.cache_clear()

        captured = {}

        def capture_request(request):
            import json
            captured["body"] = json.loads(request.content)
            return Response(200, json={"Id": 5, "Name": "auth-stack"})

        mock_api.post(url__regex=r"/stacks/create/standalone/repository.*").mock(side_effect=capture_request)

        # Create a new client that picks up the refreshed settings
        from mcp_container.clients.portainer import PortainerClient as PC
        c = PC(base_url="http://localhost:9000", api_key="test-key")
        await c.create_stack_git(1, "auth-stack", "https://gitlab.example.com/private/repo.git")
        await c.close()

        assert captured["body"]["repositoryAuthentication"] is True
        assert captured["body"]["repositoryUsername"] == "deploy-bot"
        assert captured["body"]["repositoryPassword"] == "glpat-secret"

    @pytest.mark.asyncio
    async def test_update_stack_string(self, test_settings, mock_api, client):
        mock_api.put(url__regex=r"/stacks/1.*").mock(
            return_value=Response(200, json={"Id": 1, "Name": "web"})
        )
        result = await client.update_stack_string(1, 1, "version: '3'")
        assert result["Id"] == 1
        await client.close()

    @pytest.mark.asyncio
    async def test_update_stack_git(self, test_settings, mock_api, client):
        mock_api.put(url__regex=r"/stacks/1.*").mock(
            return_value=Response(200, json={"Id": 1, "Name": "web"})
        )
        result = await client.update_stack_git(
            1, 1, "https://gitlab.example.com/group/repo.git"
        )
        assert result["Id"] == 1
        await client.close()

    @pytest.mark.asyncio
    async def test_redeploy_stack(self, test_settings, mock_api, client):
        mock_api.put(url__regex=r"/stacks/1/git/redeploy.*").mock(
            return_value=Response(200, json={"Id": 1, "Name": "web"})
        )
        result = await client.redeploy_stack(1, 1)
        assert result["Id"] == 1
        await client.close()

    @pytest.mark.asyncio
    async def test_start_stack(self, test_settings, mock_api, client):
        mock_api.post(url__regex=r"/stacks/1/start.*").mock(
            return_value=Response(200, json={"Id": 1})
        )
        result = await client.start_stack(1, 1)
        assert result["Id"] == 1
        await client.close()

    @pytest.mark.asyncio
    async def test_stop_stack(self, test_settings, mock_api, client):
        mock_api.post(url__regex=r"/stacks/1/stop.*").mock(
            return_value=Response(200, json={"Id": 1})
        )
        result = await client.stop_stack(1, 1)
        assert result["Id"] == 1
        await client.close()
