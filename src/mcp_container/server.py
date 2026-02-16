"""mcp-container MCP server."""

from fastmcp import FastMCP

from mcp_container.tools import register_tools

mcp = FastMCP("mcp-container")

register_tools(mcp)


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
