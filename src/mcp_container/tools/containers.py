"""Container tools — inspect, logs, start/stop/restart (no delete, no exec)."""

from fastmcp import FastMCP

from mcp_container.clients import get_client
from mcp_container.models.containers import Container, ContainerStats


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_containers(
        endpoint_id: int,
        all: bool = True,
        status: str | None = None,
        label: str | None = None,
        provider: str = "",
    ) -> str:
        """List containers on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
            all: Include stopped containers (default True).
            status: Filter by status (running, exited, paused, etc.).
            label: Filter by label (e.g. 'com.docker.compose.project=mystack').
            provider: Provider instance name. Empty = default provider.
        """
        filters = {}
        if status:
            filters["status"] = [status]
        if label:
            filters["label"] = [label]
        client = get_client(provider)
        data = await client.list_containers(endpoint_id, all=all, filters=filters or None)
        containers = [Container.from_api(c) for c in data]
        return "\n".join(str(c) for c in containers)

    @mcp.tool()
    async def get_container(endpoint_id: int, container_id: str, provider: str = "") -> str:
        """Inspect a container — full details including config, mounts, network settings.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_container(endpoint_id, container_id)
        return str(Container.from_api(data))

    @mcp.tool()
    async def get_container_logs(
        endpoint_id: int,
        container_id: str,
        tail: str = "100",
        since: int = 0,
        timestamps: bool = False,
        provider: str = "",
    ) -> str:
        """Read container logs.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            tail: Number of lines from the end (default "100"). Use "all" for everything.
            since: Unix timestamp — only return logs after this time.
            timestamps: Prefix each log line with its timestamp.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        return await client.get_container_logs(endpoint_id, container_id, tail, since, timestamps)

    @mcp.tool()
    async def start_container(endpoint_id: int, container_id: str, provider: str = "") -> str:
        """Start a stopped container.

        Requires: Environment administrator or appropriate access policy on the endpoint

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        await client.start_container(endpoint_id, container_id)
        return f"Container {container_id} started."

    @mcp.tool()
    async def stop_container(endpoint_id: int, container_id: str, provider: str = "") -> str:
        """Stop a running container.

        Requires: Environment administrator or appropriate access policy on the endpoint

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        await client.stop_container(endpoint_id, container_id)
        return f"Container {container_id} stopped."

    @mcp.tool()
    async def restart_container(endpoint_id: int, container_id: str, provider: str = "") -> str:
        """Restart a container.

        Requires: Environment administrator or appropriate access policy on the endpoint

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        await client.restart_container(endpoint_id, container_id)
        return f"Container {container_id} restarted."

    @mcp.tool()
    async def get_container_stats(endpoint_id: int, container_id: str, provider: str = "") -> str:
        """Get CPU, memory, and network stats for a container (point-in-time snapshot).

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the container is on.
            container_id: Container ID or name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_container_stats(endpoint_id, container_id)
        return str(ContainerStats.from_api(data))
