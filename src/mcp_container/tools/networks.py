"""Network tools."""

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission
from hardmcp.models.container import Network


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_networks(endpoint_id: int) -> str:
        """List all Docker networks on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
        """
        data = await client.list_networks(endpoint_id)
        networks = [Network.from_api(n) for n in data]
        return "\n".join(str(n) for n in networks)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_network(endpoint_id: int, network_id: str) -> str:
        """Get detailed information about a Docker network.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the network is on.
            network_id: Network ID or name.
        """
        data = await client.get_network(endpoint_id, network_id)
        return str(Network.from_api(data))

    @tool_with_permission(mcp, perms, PermissionCategory.WRITE)
    async def create_network(endpoint_id: int, name: str, driver: str = "bridge") -> str:
        """Create a new Docker network.

        Args:
            endpoint_id: The endpoint to create the network on.
            name: Network name.
            driver: Network driver (default "bridge").
        """
        data = await client.create_network(endpoint_id, name, driver=driver)
        return f"===\nid: {data.get('Id', '')[:12]}\nwarning: {data.get('Warning', '')}\n==="

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def delete_network(endpoint_id: int, network_id: str) -> str:
        """Delete a Docker network.

        Args:
            endpoint_id: The endpoint the network is on.
            network_id: Network ID or name.
        """
        await client.delete_network(endpoint_id, network_id)
        return f"Network {network_id} deleted."

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def prune_networks(endpoint_id: int) -> str:
        """Remove all unused networks on an endpoint.

        Args:
            endpoint_id: The endpoint to prune networks on.
        """
        data = await client.prune_networks(endpoint_id)
        return f"===\nnetworks_deleted: {data.get('NetworksDeleted', [])}\n==="
