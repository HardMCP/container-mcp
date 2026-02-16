"""Auto-register all tool modules."""

from fastmcp import FastMCP

from mcp_container.tools import containers as containers_tools
from mcp_container.tools import endpoints as endpoints_tools
from mcp_container.tools import images as images_tools
from mcp_container.tools import networks as networks_tools
from mcp_container.tools import providers as providers_tools
from mcp_container.tools import stacks as stacks_tools
from mcp_container.tools import volumes as volumes_tools


def register_tools(mcp: FastMCP) -> None:
    """Register all tools with the MCP server."""
    providers_tools.register(mcp)
    endpoints_tools.register(mcp)
    stacks_tools.register(mcp)
    containers_tools.register(mcp)
    images_tools.register(mcp)
    volumes_tools.register(mcp)
    networks_tools.register(mcp)

    @mcp.tool()
    async def list_providers() -> str:
        """List all configured container provider instances."""
        from mcp_container.config import get_provider_names, get_provider_config

        names = get_provider_names()
        if not names:
            return "No container providers configured."
        lines = []
        for name in names:
            cfg = get_provider_config(name)
            ptype = cfg.get("type", "portainer")
            url = cfg.get("url", "")
            lines.append(f"- {name}: type={ptype} url={url}")
        return "\n".join(lines)
