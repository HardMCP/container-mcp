"""Abstract base class for container provider clients."""

from __future__ import annotations

from abc import abstractmethod

from hardmcp.client import BaseClient


class ContainerClient(BaseClient):
    """Abstract container provider client.

    All provider-specific API mapping happens in the provider implementation.
    """

    # --- Endpoints ---

    @abstractmethod
    async def list_endpoints(self) -> list[dict]: ...

    @abstractmethod
    async def get_endpoint(self, endpoint_id: int) -> dict: ...

    # --- Stacks ---

    @abstractmethod
    async def list_stacks(self) -> list[dict]: ...

    @abstractmethod
    async def get_stack(self, stack_id: int) -> dict: ...

    @abstractmethod
    async def get_stack_file(self, stack_id: int) -> dict: ...

    @abstractmethod
    async def create_stack_string(self, endpoint_id: int, name: str, stack_file_content: str, env: list[dict] | None = None) -> dict: ...

    @abstractmethod
    async def create_stack_git(self, endpoint_id: int, name: str, repository_url: str, repository_reference: str = "refs/heads/main", compose_file: str = "compose.yaml", env: list[dict] | None = None) -> dict: ...

    @abstractmethod
    async def update_stack_string(self, stack_id: int, endpoint_id: int, stack_file_content: str, env: list[dict] | None = None, prune: bool = False, pull_image: bool = False) -> dict: ...

    @abstractmethod
    async def update_stack_git(self, stack_id: int, endpoint_id: int, repository_url: str, repository_reference: str = "refs/heads/main", compose_file: str = "compose.yaml", env: list[dict] | None = None, prune: bool = False, pull_image: bool = False) -> dict: ...

    @abstractmethod
    async def redeploy_stack(self, stack_id: int, endpoint_id: int, pull_image: bool = True, env: list[dict] | None = None) -> dict: ...

    @abstractmethod
    async def start_stack(self, stack_id: int, endpoint_id: int) -> dict: ...

    @abstractmethod
    async def stop_stack(self, stack_id: int, endpoint_id: int) -> dict: ...

    @abstractmethod
    async def delete_stack(self, stack_id: int, endpoint_id: int) -> None: ...

    # --- Containers ---

    @abstractmethod
    async def list_containers(self, endpoint_id: int, all: bool = True, filters: dict | None = None) -> list[dict]: ...

    @abstractmethod
    async def get_container(self, endpoint_id: int, container_id: str) -> dict: ...

    @abstractmethod
    async def get_container_logs(self, endpoint_id: int, container_id: str, tail: str = "100", since: int = 0, timestamps: bool = False) -> str: ...

    @abstractmethod
    async def create_container(self, endpoint_id: int, image: str, name: str = "", **kwargs) -> dict: ...

    @abstractmethod
    async def start_container(self, endpoint_id: int, container_id: str) -> None: ...

    @abstractmethod
    async def stop_container(self, endpoint_id: int, container_id: str) -> None: ...

    @abstractmethod
    async def restart_container(self, endpoint_id: int, container_id: str) -> None: ...

    @abstractmethod
    async def delete_container(self, endpoint_id: int, container_id: str, force: bool = False) -> None: ...

    @abstractmethod
    async def kill_container(self, endpoint_id: int, container_id: str, signal: str = "SIGKILL") -> None: ...

    @abstractmethod
    async def get_container_stats(self, endpoint_id: int, container_id: str) -> dict: ...

    @abstractmethod
    async def exec_container(self, endpoint_id: int, container_id: str, cmd: list[str]) -> dict: ...

    # --- Images ---

    @abstractmethod
    async def list_images(self, endpoint_id: int) -> list[dict]: ...

    @abstractmethod
    async def get_image(self, endpoint_id: int, image_id: str) -> dict: ...

    @abstractmethod
    async def delete_image(self, endpoint_id: int, image_id: str, force: bool = False) -> None: ...

    @abstractmethod
    async def prune_images(self, endpoint_id: int) -> dict: ...

    # --- Volumes ---

    @abstractmethod
    async def list_volumes(self, endpoint_id: int) -> dict: ...

    @abstractmethod
    async def get_volume(self, endpoint_id: int, volume_name: str) -> dict: ...

    @abstractmethod
    async def create_volume(self, endpoint_id: int, name: str, driver: str = "local") -> dict: ...

    @abstractmethod
    async def delete_volume(self, endpoint_id: int, volume_name: str) -> None: ...

    @abstractmethod
    async def prune_volumes(self, endpoint_id: int) -> dict: ...

    # --- Networks ---

    @abstractmethod
    async def list_networks(self, endpoint_id: int) -> list[dict]: ...

    @abstractmethod
    async def get_network(self, endpoint_id: int, network_id: str) -> dict: ...

    @abstractmethod
    async def create_network(self, endpoint_id: int, name: str, driver: str = "bridge") -> dict: ...

    @abstractmethod
    async def delete_network(self, endpoint_id: int, network_id: str) -> None: ...

    @abstractmethod
    async def prune_networks(self, endpoint_id: int) -> dict: ...

    # --- Users ---

    @abstractmethod
    async def list_users(self) -> list[dict]: ...

    @abstractmethod
    async def get_user(self, user_id: int) -> dict: ...

    @abstractmethod
    async def create_user(self, username: str, password: str, role: int = 2) -> dict: ...

    @abstractmethod
    async def update_user(self, user_id: int, **kwargs) -> dict: ...

    @abstractmethod
    async def delete_user(self, user_id: int) -> None: ...

    # --- Registries ---

    @abstractmethod
    async def list_registries(self) -> list[dict]: ...

    @abstractmethod
    async def get_registry(self, registry_id: int) -> dict: ...

    @abstractmethod
    async def create_registry(self, name: str, url: str, **kwargs) -> dict: ...

    @abstractmethod
    async def update_registry(self, registry_id: int, **kwargs) -> dict: ...

    @abstractmethod
    async def delete_registry(self, registry_id: int) -> None: ...

    # --- Teams ---

    @abstractmethod
    async def list_teams(self) -> list[dict]: ...

    @abstractmethod
    async def get_team(self, team_id: int) -> dict: ...

    @abstractmethod
    async def create_team(self, name: str) -> dict: ...

    @abstractmethod
    async def update_team(self, team_id: int, name: str) -> dict: ...

    @abstractmethod
    async def delete_team(self, team_id: int) -> None: ...
