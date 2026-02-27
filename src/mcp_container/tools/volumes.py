"""Volume tools."""

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission
from hardmcp.models.container import Volume


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_volumes(endpoint_id: int) -> str:
        """List all Docker volumes on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
        """
        data = await client.list_volumes(endpoint_id)
        volumes = [Volume.from_api(v) for v in data.get("Volumes", [])]
        return "\n".join(str(v) for v in volumes)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_volume(endpoint_id: int, volume_name: str) -> str:
        """Get detailed information about a Docker volume.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the volume is on.
            volume_name: Volume name.
        """
        data = await client.get_volume(endpoint_id, volume_name)
        return str(Volume.from_api(data))

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_volume(endpoint_id: int, name: str, driver: str = "local") -> str:
        """Create a new Docker volume.

        Args:
            endpoint_id: The endpoint to create the volume on.
            name: Volume name.
            driver: Volume driver (default "local").
        """
        data = await client.create_volume(endpoint_id, name, driver=driver)
        return str(Volume.from_api(data))

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def delete_volume(endpoint_id: int, volume_name: str) -> str:
        """Delete a Docker volume.

        Args:
            endpoint_id: The endpoint the volume is on.
            volume_name: Volume name.
        """
        await client.delete_volume(endpoint_id, volume_name)
        return f"Volume {volume_name} deleted."

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def prune_volumes(endpoint_id: int) -> str:
        """Remove all unused volumes on an endpoint.

        Args:
            endpoint_id: The endpoint to prune volumes on.
        """
        data = await client.prune_volumes(endpoint_id)
        return f"===\nspace_reclaimed: {data.get('SpaceReclaimed', 0)}\n==="
