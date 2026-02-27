"""Image tools."""

from fastmcp import FastMCP

from hardmcp.permissions import PermissionCategory, PermissionConfig
from hardmcp.server import tool_with_permission
from hardmcp.models.container import Image


def register(mcp: FastMCP, perms: PermissionConfig, client) -> None:
    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def list_images(endpoint_id: int) -> str:
        """List all Docker images on an endpoint.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint to query.
        """
        data = await client.list_images(endpoint_id)
        images = [Image.from_api(i) for i in data]
        return "\n".join(str(i) for i in images)

    @tool_with_permission(mcp, perms, PermissionCategory.READ)
    async def get_image(endpoint_id: int, image_id: str) -> str:
        """Get detailed information about a Docker image.

        Requires: Authenticated user with endpoint access

        Args:
            endpoint_id: The endpoint the image is on.
            image_id: Image ID or name:tag.
        """
        data = await client.get_image(endpoint_id, image_id)
        return str(Image.from_api(data))

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def delete_image(endpoint_id: int, image_id: str, force: bool = False) -> str:
        """Delete a Docker image.

        Args:
            endpoint_id: The endpoint the image is on.
            image_id: Image ID or name:tag.
            force: Force remove the image.
        """
        await client.delete_image(endpoint_id, image_id, force=force)
        return f"Image {image_id} deleted."

    @tool_with_permission(mcp, perms, PermissionCategory.DELETE)
    async def prune_images(endpoint_id: int) -> str:
        """Remove all unused images on an endpoint.

        Args:
            endpoint_id: The endpoint to prune images on.
        """
        data = await client.prune_images(endpoint_id)
        return f"===\nspace_reclaimed: {data.get('SpaceReclaimed', 0)}\n==="
