"""Auto-register all tool modules."""

from fastmcp import FastMCP

from hardmcp.config import ProviderConfig
from hardmcp.permissions import PermissionConfig

from mcp_container.tools import (
    endpoints as endpoints_tools,
    stacks as stacks_tools,
    containers as containers_tools,
    images as images_tools,
    volumes as volumes_tools,
    networks as networks_tools,
)


def register_all(
    mcp: FastMCP,
    provider_config: ProviderConfig,
    permission_config: PermissionConfig,
    client,
) -> None:
    """Register all tools with the MCP server."""
    endpoints_tools.register(mcp, permission_config, client)
    stacks_tools.register(mcp, permission_config, client)
    containers_tools.register(mcp, permission_config, client)
    images_tools.register(mcp, permission_config, client)
    volumes_tools.register(mcp, permission_config, client)
    networks_tools.register(mcp, permission_config, client)
