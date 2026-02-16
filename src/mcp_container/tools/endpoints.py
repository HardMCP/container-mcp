"""Endpoint tools — read-only access to Portainer environments."""

from fastmcp import FastMCP

from mcp_container.clients import get_client
from mcp_container.models.endpoints import Endpoint


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_endpoints(provider: str = "") -> str:
        """List all Docker environments/endpoints registered in Portainer.

        Requires: Authenticated user

        Args:
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.list_endpoints()
        endpoints = [Endpoint.from_api(e) for e in data]
        return "\n".join(str(e) for e in endpoints)

    @mcp.tool()
    async def get_endpoint(endpoint_id: int, provider: str = "") -> str:
        """Get detailed information about a specific Portainer endpoint/environment.

        Requires: Authenticated user

        Args:
            endpoint_id: The numeric ID of the endpoint.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_endpoint(endpoint_id)
        return str(Endpoint.from_api(data))
