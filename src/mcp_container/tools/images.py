"""Image tools — read-only."""

from fastmcp import FastMCP

from mcp_container.clients import get_client
from mcp_container.models.images import Image


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_images(endpoint_id: int, provider: str = "") -> str:
        """List all Docker images on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.list_images(endpoint_id)
        images = [Image.from_api(i) for i in data]
        return "\n".join(str(i) for i in images)

    @mcp.tool()
    async def get_image(endpoint_id: int, image_id: str, provider: str = "") -> str:
        """Get detailed information about a Docker image.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the image is on.
            image_id: Image ID or name:tag.
            provider: Provider instance name. Empty = default provider.
        """
        client = get_client(provider)
        data = await client.get_image(endpoint_id, image_id)
        return str(Image.from_api(data))
