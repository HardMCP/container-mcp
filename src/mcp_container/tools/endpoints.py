"""Endpoint tools — read-only access to Portainer environments."""

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission
from hardmcp.models.container import Endpoint


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_endpoints() -> str:
        """List all Docker environments/endpoints registered in Portainer.

        Requires: Authenticated user
        """
        data = await client.list_endpoints()
        endpoints = [Endpoint.from_api(e) for e in data]
        return "\n".join(str(e) for e in endpoints)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_endpoint(endpoint_id: int) -> str:
        """Get detailed information about a specific Portainer endpoint/environment.

        Requires: Authenticated user

        Args:
            endpoint_id: The numeric ID of the endpoint.
        """
        data = await client.get_endpoint(endpoint_id)
        return str(Endpoint.from_api(data))
