"""mcp-container MCP server."""

from fastmcp import FastMCP

from mcp_container.tools import register_tools

mcp = FastMCP("mcp-container")

register_tools(mcp)


def main():
    """Run the MCP server."""
    import os

    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport in ("sse", "streamable-http"):
        from mcp_container.auth import TokenAuthMiddleware

        app = mcp.http_app(transport=transport)
        app.add_middleware(TokenAuthMiddleware)

        import uvicorn

        host = os.environ.get("MCP_HOST", "0.0.0.0")
        port = int(os.environ.get("MCP_PORT", "8000"))
        uvicorn.run(app, host=host, port=port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
