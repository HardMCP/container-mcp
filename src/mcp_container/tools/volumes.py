"""Volume tools — read-only."""

from fastmcp import FastMCP

from mcp_container.clients import get_client
from mcp_container.models.volumes import Volume


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_volumes(endpoint_id: int, provider: str = "") -> str:
        """List all Docker volumes on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.list_volumes(endpoint_id)
        volumes = [Volume.from_api(v) for v in data.get("Volumes", [])]
        return "\n".join(str(v) for v in volumes)

    @mcp.tool()
    async def get_volume(endpoint_id: int, volume_name: str, provider: str = "") -> str:
        """Get detailed information about a Docker volume.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the volume is on.
            volume_name: Volume name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_volume(endpoint_id, volume_name)
        return str(Volume.from_api(data))
