"""Provider discovery tool."""

from fastmcp import FastMCP

from mcp_container.config import get_provider_names


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_providers() -> str:
        """List all configured container provider instances.

        Returns the names of all configured providers. Use these names as the
        `provider` parameter in other tools to target a specific instance.
        """
        names = get_provider_names()
        if not names:
            return "No container providers configured."
        default = names[0]
        lines = [f"Configured providers ({len(names)}):"]
        for name in names:
            suffix = " (default)" if name == default else ""
            lines.append(f"  - {name}{suffix}")
        return "\n".join(lines)
