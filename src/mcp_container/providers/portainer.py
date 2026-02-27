"""Portainer API v2 client — extends BaseHttpClient + ContainerClient."""

from __future__ import annotations

import json as json_mod

from hardmcp.client import BaseHttpClient
from hardmcp.config import ProviderConfig
from mcp_container.client import ContainerClient


class PortainerClient(ContainerClient, BaseHttpClient):
    """Async HTTP client for Portainer API v2."""

    def __init__(self, config: ProviderConfig):
        base_url = (config.base_url or "https://portainer.example.com").rstrip("/") + "/api"
        api_key = config.token
        ContainerClient.__init__(self, config)
        BaseHttpClient.__init__(
            self,
            config,
            base_url=base_url,
            headers={"X-API-Key": api_key},
            timeout=30.0,
        )

    async def close(self) -> None:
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
        body: dict = {"name": name, "stackFileContent": stack_file_content}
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
        username = self._config.extra.get("git_username", "")
        token = self._config.extra.get("git_token_repo_read", "")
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
        username = self._config.extra.get("git_username", "")
        token = self._config.extra.get("git_token_repo_read", "")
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
        stack = await self.get_stack(stack_id)
        if stack.get("GitConfig") is None:
            raise ValueError(
                f"Stack '{stack.get('Name', stack_id)}' is not git-based. "
                f"redeploy_stack only works with git-backed stacks. "
                f"Use update_stack_string to update inline stacks."
            )
        has_auth = stack.get("GitConfig", {}).get("Authentication") is not None
        body: dict = {"pullImage": pull_image, "repositoryAuthentication": has_auth}
        if env:
            body["env"] = env
        return await self.put(
            f"/stacks/{stack_id}/git/redeploy",
            params={"endpointId": endpoint_id},
            json=body,
        )

    async def start_stack(self, stack_id: int, endpoint_id: int) -> dict:
        return await self.post(f"/stacks/{stack_id}/start", params={"endpointId": endpoint_id})

    async def stop_stack(self, stack_id: int, endpoint_id: int) -> dict:
        return await self.post(f"/stacks/{stack_id}/stop", params={"endpointId": endpoint_id})

    async def delete_stack(self, stack_id: int, endpoint_id: int) -> None:
        await self.delete(f"/stacks/{stack_id}", params={"endpointId": endpoint_id})

    # --- Containers ---

    async def list_containers(self, endpoint_id: int, all: bool = True, filters: dict | None = None) -> list[dict]:
        params: dict = {"all": str(all).lower()}
        if filters:
            params["filters"] = json_mod.dumps(filters)
        return await self.get(f"/endpoints/{endpoint_id}/docker/containers/json", params=params)

    async def get_container(self, endpoint_id: int, container_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/json")

    async def get_container_logs(self, endpoint_id: int, container_id: str, tail: str = "100", since: int = 0, timestamps: bool = False) -> str:
        return await self.get_text(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/logs",
            params={"stdout": "true", "stderr": "true", "tail": tail, "since": since, "timestamps": str(timestamps).lower()},
        )

    async def create_container(self, endpoint_id: int, image: str, name: str = "", **kwargs) -> dict:
        body: dict = {"Image": image, **kwargs}
        params = {}
        if name:
            params["name"] = name
        return await self.post(f"/endpoints/{endpoint_id}/docker/containers/create", params=params, json=body)

    async def start_container(self, endpoint_id: int, container_id: str) -> None:
        resp = await self._http.post(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/start")
        if resp.status_code != 304:
            resp.raise_for_status()

    async def stop_container(self, endpoint_id: int, container_id: str) -> None:
        resp = await self._http.post(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/stop")
        if resp.status_code != 304:
            resp.raise_for_status()

    async def restart_container(self, endpoint_id: int, container_id: str) -> None:
        resp = await self._http.post(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/restart")
        resp.raise_for_status()

    async def delete_container(self, endpoint_id: int, container_id: str, force: bool = False) -> None:
        await self.delete(f"/endpoints/{endpoint_id}/docker/containers/{container_id}", params={"force": str(force).lower()})

    async def kill_container(self, endpoint_id: int, container_id: str, signal: str = "SIGKILL") -> None:
        resp = await self._http.post(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/kill", params={"signal": signal})
        resp.raise_for_status()

    async def get_container_stats(self, endpoint_id: int, container_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/containers/{container_id}/stats", params={"stream": "false"})

    async def exec_container(self, endpoint_id: int, container_id: str, cmd: list[str]) -> dict:
        return await self.post(
            f"/endpoints/{endpoint_id}/docker/containers/{container_id}/exec",
            json={"AttachStdout": True, "AttachStderr": True, "Cmd": cmd},
        )

    # --- Images ---

    async def list_images(self, endpoint_id: int) -> list[dict]:
        return await self.get(f"/endpoints/{endpoint_id}/docker/images/json")

    async def get_image(self, endpoint_id: int, image_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/images/{image_id}/json")

    async def delete_image(self, endpoint_id: int, image_id: str, force: bool = False) -> None:
        await self.delete(f"/endpoints/{endpoint_id}/docker/images/{image_id}", params={"force": str(force).lower()})

    async def prune_images(self, endpoint_id: int) -> dict:
        return await self.post(f"/endpoints/{endpoint_id}/docker/images/prune")

    # --- Volumes ---

    async def list_volumes(self, endpoint_id: int) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/volumes")

    async def get_volume(self, endpoint_id: int, volume_name: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/volumes/{volume_name}")

    async def create_volume(self, endpoint_id: int, name: str, driver: str = "local") -> dict:
        return await self.post(f"/endpoints/{endpoint_id}/docker/volumes/create", json={"Name": name, "Driver": driver})

    async def delete_volume(self, endpoint_id: int, volume_name: str) -> None:
        await self.delete(f"/endpoints/{endpoint_id}/docker/volumes/{volume_name}")

    async def prune_volumes(self, endpoint_id: int) -> dict:
        return await self.post(f"/endpoints/{endpoint_id}/docker/volumes/prune")

    # --- Networks ---

    async def list_networks(self, endpoint_id: int) -> list[dict]:
        return await self.get(f"/endpoints/{endpoint_id}/docker/networks")

    async def get_network(self, endpoint_id: int, network_id: str) -> dict:
        return await self.get(f"/endpoints/{endpoint_id}/docker/networks/{network_id}")

    async def create_network(self, endpoint_id: int, name: str, driver: str = "bridge") -> dict:
        return await self.post(f"/endpoints/{endpoint_id}/docker/networks/create", json={"Name": name, "Driver": driver})

    async def delete_network(self, endpoint_id: int, network_id: str) -> None:
        await self.delete(f"/endpoints/{endpoint_id}/docker/networks/{network_id}")

    async def prune_networks(self, endpoint_id: int) -> dict:
        return await self.post(f"/endpoints/{endpoint_id}/docker/networks/prune")

    # --- Users ---

    async def list_users(self) -> list[dict]:
        return await self.get("/users")

    async def get_user(self, user_id: int) -> dict:
        return await self.get(f"/users/{user_id}")

    async def create_user(self, username: str, password: str, role: int = 2) -> dict:
        return await self.post("/users", json={"Username": username, "Password": password, "Role": role})

    async def update_user(self, user_id: int, **kwargs) -> dict:
        return await self.put(f"/users/{user_id}", json=kwargs)

    async def delete_user(self, user_id: int) -> None:
        await self.delete(f"/users/{user_id}")

    # --- Registries ---

    async def list_registries(self) -> list[dict]:
        return await self.get("/registries")

    async def get_registry(self, registry_id: int) -> dict:
        return await self.get(f"/registries/{registry_id}")

    async def create_registry(self, name: str, url: str, **kwargs) -> dict:
        return await self.post("/registries", json={"Name": name, "URL": url, **kwargs})

    async def update_registry(self, registry_id: int, **kwargs) -> dict:
        return await self.put(f"/registries/{registry_id}", json=kwargs)

    async def delete_registry(self, registry_id: int) -> None:
        await self.delete(f"/registries/{registry_id}")

    # --- Teams ---

    async def list_teams(self) -> list[dict]:
        return await self.get("/teams")

    async def get_team(self, team_id: int) -> dict:
        return await self.get(f"/teams/{team_id}")

    async def create_team(self, name: str) -> dict:
        return await self.post("/teams", json={"Name": name})

    async def update_team(self, team_id: int, name: str) -> dict:
        return await self.put(f"/teams/{team_id}", json={"Name": name})

    async def delete_team(self, team_id: int) -> None:
        await self.delete(f"/teams/{team_id}")
