"""Container tools — inspect, logs, start/stop/restart, create, delete, exec."""

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission
from hardmcp.models.container import Container, ContainerStats


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_containers(
        endpoint_id: int,
        all: bool = True,
        status: str | None = None,
        label: str | None = None,
    ) -> str:
        """List containers on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
            all: Include stopped containers (default True).
            status: Filter by status (running, exited, paused, etc.).
            label: Filter by label (e.g. 'com.docker.compose.project=mystack').
        """
        filters = {}
        if status:
            filters["status"] = [status]
        if label:
            filters["label"] = [label]
        data = await client.list_containers(endpoint_id, all=all, filters=filters or None)
        containers = [Container.from_api(c) for c in data]
        return "\n".join(str(c) for c in containers)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_container(endpoint_id: int, container_id: str) -> str:
        """Inspect a container — full details including config, mounts, network settings.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
        """
        data = await client.get_container(endpoint_id, container_id)
        return str(Container.from_api(data))

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_container_logs(
        endpoint_id: int,
        container_id: str,
        tail: str = "100",
        since: int = 0,
        timestamps: bool = False,
    ) -> str:
        """Read container logs.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            tail: Number of lines from the end (default "100"). Use "all" for everything.
            since: Unix timestamp — only return logs after this time.
            timestamps: Prefix each log line with its timestamp.
        """
        return await client.get_container_logs(endpoint_id, container_id, tail, since, timestamps)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_container_stats(endpoint_id: int, container_id: str) -> str:
        """Get CPU, memory, and network stats for a container (point-in-time snapshot).

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
        """
        data = await client.get_container_stats(endpoint_id, container_id)
        return str(ContainerStats.from_api(data))

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_container(endpoint_id: int, image: str, name: str = "") -> str:
        """Create a new container from an image.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint to create the container on.
            image: Docker image to use (e.g. 'nginx:latest').
            name: Optional container name.
        """
        data = await client.create_container(endpoint_id, image, name=name)
        return f"===\nid: {data.get('Id', '')[:12]}\nwarnings: {data.get('Warnings', [])}\n==="

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def start_container(endpoint_id: int, container_id: str) -> str:
        """Start a stopped container.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
        """
        await client.start_container(endpoint_id, container_id)
        return f"Container {container_id} started."

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def stop_container(endpoint_id: int, container_id: str) -> str:
        """Stop a running container.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
        """
        await client.stop_container(endpoint_id, container_id)
        return f"Container {container_id} stopped."

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def restart_container(endpoint_id: int, container_id: str) -> str:
        """Restart a container.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
        """
        await client.restart_container(endpoint_id, container_id)
        return f"Container {container_id} restarted."

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def exec_container(endpoint_id: int, container_id: str, cmd: list[str]) -> str:
        """Execute a command in a running container.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            cmd: Command to execute as a list of strings.
        """
        data = await client.exec_container(endpoint_id, container_id, cmd)
        return f"===\nexec_id: {data.get('Id', '')}\n==="

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def delete_container(endpoint_id: int, container_id: str, force: bool = False) -> str:
        """Delete a container.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            force: Force remove a running container.
        """
        await client.delete_container(endpoint_id, container_id, force=force)
        return f"Container {container_id} deleted."

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def kill_container(endpoint_id: int, container_id: str, signal: str = "SIGKILL") -> str:
        """Kill a container with a signal.

        Requires: Environment administrator or appropriate access policy

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            signal: Signal to send (default SIGKILL).
        """
        await client.kill_container(endpoint_id, container_id, signal=signal)
        return f"Container {container_id} killed with {signal}."
