"""Abstract base class for container provider clients."""

from __future__ import annotations

from abc import ABC, abstractmethod


class ContainerClient(ABC):
    """Abstract container provider client."""

    @property
    @abstractmethod
    def provider_name(self) -> str: ...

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
    async def create_stack_git(self, endpoint_id: int, name: str, repository_url: str, repository_reference: str = "refs/heads/main", compose_file: str = "docker-compose.yml", env: list[dict] | None = None) -> dict: ...

    @abstractmethod
    async def update_stack_string(self, stack_id: int, endpoint_id: int, stack_file_content: str, env: list[dict] | None = None, prune: bool = False, pull_image: bool = False) -> dict: ...

    @abstractmethod
    async def update_stack_git(self, stack_id: int, endpoint_id: int, repository_url: str, repository_reference: str = "refs/heads/main", compose_file: str = "docker-compose.yml", env: list[dict] | None = None, prune: bool = False, pull_image: bool = False) -> dict: ...

    @abstractmethod
    async def redeploy_stack(self, stack_id: int, endpoint_id: int, pull_image: bool = True, env: list[dict] | None = None) -> dict: ...

    @abstractmethod
    async def start_stack(self, stack_id: int, endpoint_id: int) -> dict: ...

    @abstractmethod
    async def stop_stack(self, stack_id: int, endpoint_id: int) -> dict: ...

    # --- Containers ---

    @abstractmethod
    async def list_containers(self, endpoint_id: int, all: bool = True, filters: dict | None = None) -> list[dict]: ...

    @abstractmethod
    async def get_container(self, endpoint_id: int, container_id: str) -> dict: ...

    @abstractmethod
    async def get_container_logs(self, endpoint_id: int, container_id: str, tail: str = "100", since: int = 0, timestamps: bool = False) -> str: ...

    @abstractmethod
    async def start_container(self, endpoint_id: int, container_id: str) -> None: ...

    @abstractmethod
    async def stop_container(self, endpoint_id: int, container_id: str) -> None: ...

    @abstractmethod
    async def restart_container(self, endpoint_id: int, container_id: str) -> None: ...

    @abstractmethod
    async def get_container_stats(self, endpoint_id: int, container_id: str) -> dict: ...

    # --- Images ---

    @abstractmethod
    async def list_images(self, endpoint_id: int) -> list[dict]: ...

    @abstractmethod
    async def get_image(self, endpoint_id: int, image_id: str) -> dict: ...

    # --- Volumes ---

    @abstractmethod
    async def list_volumes(self, endpoint_id: int) -> dict: ...

    @abstractmethod
    async def get_volume(self, endpoint_id: int, volume_name: str) -> dict: ...

    # --- Networks ---

    @abstractmethod
    async def list_networks(self, endpoint_id: int) -> list[dict]: ...

    @abstractmethod
    async def get_network(self, endpoint_id: int, network_id: str) -> dict: ...

    @abstractmethod
    async def close(self) -> None: ...
