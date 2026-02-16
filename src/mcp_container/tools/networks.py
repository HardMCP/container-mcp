"""Network tools — read-only."""

from fastmcp import FastMCP

from mcp_container.clients import get_client
from mcp_container.models.networks import Network


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_networks(endpoint_id: int, provider: str = "") -> str:
        """List all Docker networks on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.list_networks(endpoint_id)
        networks = [Network.from_api(n) for n in data]
        return "\n".join(str(n) for n in networks)

    @mcp.tool()
    async def get_network(endpoint_id: int, network_id: str, provider: str = "") -> str:
        """Get detailed information about a Docker network.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the network is on.
            network_id: Network ID or name.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_network(endpoint_id, network_id)
        return str(Network.from_api(data))
