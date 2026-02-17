"""Portainer API v2 client — httpx.AsyncClient wrapper."""

from __future__ import annotations

import httpx

from mcp_container.clients.base import ContainerClient


class PortainerClient(ContainerClient):
    """Async HTTP client for Portainer API v2."""

    def __init__(self, config: dict | None = None, name: str = "default"):
        config = config or {}
        base_url = config.get("url", "https://portainer.example.com").rstrip("/") + "/api"
        api_key = config.get("token", "")
        self._config = config
        self._name = name
        self._http = httpx.AsyncClient(
            base_url=base_url,
            headers={"X-API-Key": api_key},
            timeout=30.0,
        )

    @property
    def provider_name(self) -> str:
        return self._name

    async def get(self, path: str, **kwargs) -> dict | list:
        resp = await self._http.get(path, **kwargs)
        resp.raise_for_status()
        return resp.json()

    async def post(self, path: str, **kwargs) -> dict | list:
        resp = await self._http.post(path, **kwargs)
        resp.raise_for_status()
        return resp.json()

    async def put(self, path: str, **kwargs) -> dict | list:
        resp = await self._http.put(path, **kwargs)
        resp.raise_for_status()
        return resp.json()

    async def get_text(self, path: str, **kwargs) -> str:
        resp = await self._http.get(path, **kwargs)
        resp.raise_for_status()
        return resp.text

    async def close(self):
        await self._http.aclose()

    # --- Endpoints ---

    async def list_endpoints(self) -> list[dict]:
        return await self.get("/endpoints")

    async def get_endpoint(self, endpoint_id: int) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}")

    # --- Stacks ---

    async def list_stacks(self) -> list[dict]:
        return await self.get("/stacks")

    async def get_stack(self, stack_id: int) -> dict:
        return await self.get(f"/stacks/{stack_id}")

    async def get_stack_file(self, stack_id: int) -> dict:
        return await self.get(f"/stacks/{stack_id}/file")

    async def create_stack_string(
        self,
        endpoint_id: int,
        name: str,
        stack_file_content: str,
        env: list[dict] | None = None,
    ) -> dict:
        """Create a standalone stack from a compose string."""
        body: dict = {
            "name": name,
            "stackFileContent": stack_file_content,
        }
        if env:
            body["env"] = env
        return await self.post(
            "/stacks/create/standalone/string",
            params={"type": 2, "method": "string", "endpointId": endpoint_id},
            json=body,
        )

    async def create_stack_git(
        self,
        endpoint_id: int,
        name: str,
        repository_url: str,
        repository_reference: str = "refs/heads/main",
        compose_file: str = "compose.yaml",
        env: list[dict] | None = None,
    ) -> dict:
        """Create a standalone stack from a git repository."""
        username = self._config.get("git_username", "")
        token = self._config.get("git_token", "")
        use_auth = bool(username and token)

        body: dict = {
            "name": name,
            "repositoryURL": repository_url,
            "repositoryReferenceName": repository_reference,
            "composeFile": compose_file,
            "repositoryAuthentication": use_auth,
        }
        if use_auth:
            body["repositoryUsername"] = username
            body["repositoryPassword"] = token
        if env:
            body["env"] = env
        return await self.post(
            "/stacks/create/standalone/repository",
            params={"type": 2, "method": "repository", "endpointId": endpoint_id},
            json=body,
        )

    async def update_stack_string(
        self,
        stack_id: int,
        endpoint_id: int,
        stack_file_content: str,
        env: list[dict] | None = None,
        prune: bool = False,
        pull_image: bool = False,
    ) -> dict:
        """Update a stack with inline compose content."""
        body: dict = {
            "stackFileContent": stack_file_content,
            "prune": prune,
            "pullImage": pull_image,
        }
        if env:
            body["env"] = env
        return await self.put(
            f"/stacks/{stack_id}",
            params={"endpointId": endpoint_id},
            json=body,
        )

    async def update_stack_git(
        self,
        stack_id: int,
        endpoint_id: int,
        repository_url: str,
        repository_reference: str = "refs/heads/main",
        compose_file: str = "compose.yaml",
        env: list[dict] | None = None,
        prune: bool = False,
        pull_image: bool = False,
    ) -> dict:
        """Update a git-based stack."""
        username = self._config.get("git_username", "")
        token = self._config.get("git_token", "")
        use_auth = bool(username and token)

        body: dict = {
            "repositoryURL": repository_url,
            "repositoryReferenceName": repository_reference,
            "composeFile": compose_file,
            "repositoryAuthentication": use_auth,
            "prune": prune,
            "pullImage": pull_image,
        }
        if use_auth:
            body["repositoryUsername"] = username
            body["repositoryPassword"] = token
        if env:
            body["env"] = env
        return await self.put(
            f"/stacks/{stack_id}",
            params={"endpointId": endpoint_id},
            json=body,
        )

    async def redeploy_stack(
        self,
        stack_id: int,
        endpoint_id: int,
        pull_image: bool = True,
        env: list[dict] | None = None,
    ) -> dict:
        """Redeploy an existing stack (git-based or string-based)."""
        stack = await self.get_stack(stack_id)
        is_git = stack.get("GitConfig") is not None

        if is_git:
            username = self._config.get("git_username", "")
            token = self._config.get("git_token", "")
            use_auth = bool(username and token)

            body: dict = {
                "pullImage": pull_image,
                "repositoryAuthentication": use_auth,
            }
            if use_auth:
                body["repositoryUsername"] = username
                body["repositoryPassword"] = token
            if env:
                body["env"] = env
            return await self.put(
                f"/stacks/{stack_id}/git/redeploy",
                params={"endpointId": endpoint_id},
                json=body,
            )
        else:
            # String-based stack: fetch current file and re-PUT it
            sf = await self.get_stack_file(stack_id)
            body = {
                "stackFileContent": sf.get("StackFileContent", ""),
                "pullImage": pull_image,
            }
            if env:
                body["env"] = env
            else:
                body["env"] = stack.get("Env") or []
            return await self.put(
                f"/stacks/{stack_id}",
                params={"type": 2, "method": "string", "endpointId": endpoint_id},
                json=body,
            )

    async def start_stack(self, stack_id: int, endpoint_id: int) -> dict:
        return await self.post(
            f"/stacks/{stack_id}/start",
            params={"endpointId": endpoint_id},
        )

    async def stop_stack(self, stack_id: int, endpoint_id: int) -> dict:
        return await self.post(
            f"/stacks/{stack_id}/stop",
            params={"endpointId": endpoint_id},
        )

    # --- Containers ---

    async def list_containers(self, endpoint_id: int, all: bool = True, filters: dict | None = None) -> list[dict]:
        params: dict = {"all": str(all).lower()}
        if filters:
            import json
            params["filters"] = json.dumps(filters)
        return await self.get(f"/endpoints/{endpoint_id}/docker/containers/json", params=params)

    async def get_container(self, endpoint_id: int, container_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/json")

    async def get_container_logs(
        self,
        endpoint_id: int,
        container_id: str,
        tail: str = "100",
        since: int = 0,
        timestamps: bool = False,
    ) -> str:
        return await self.get_text(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/logs",
            params={
                "stdout": "true",
                "stderr": "true",
                "tail": tail,
                "since": since,
                "timestamps": str(timestamps).lower(),
            },
        )

    async def start_container(self, endpoint_id: int, container_id: str) -> None:
        resp = await self._http.post(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/start"
        )
        if resp.status_code != 304:
            resp.raise_for_status()

    async def stop_container(self, endpoint_id: int, container_id: str) -> None:
        resp = await self._http.post(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/stop"
        )
        if resp.status_code != 304:
            resp.raise_for_status()

    async def restart_container(self, endpoint_id: int, container_id: str) -> None:
        resp = await self._http.post(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/restart"
        )
        resp.raise_for_status()

    async def get_container_stats(self, endpoint_id: int, container_id: str) -> dict:
        return await self.get(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/stats",
            params={"stream": "false"},
        )

    # --- Images ---

    async def list_images(self, endpoint_id: int) -> list[dict]:
        return await self.get(f"/endpoints/{endpoint_id}/docker/images/json")

    async def get_image(self, endpoint_id: int, image_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/images/{image_id}/json")

    # --- Volumes ---

    async def list_volumes(self, endpoint_id: int) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/volumes")

    async def get_volume(self, endpoint_id: int, volume_name: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/volumes/{volume_name}")

    # --- Networks ---

    async def list_networks(self, endpoint_id: int) -> list[dict]:
        return await self.get(f"/endpoints/{endpoint_id}/docker/networks")

    async def get_network(self, endpoint_id: int, network_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/networks/{network_id}")
