"""MCP server exposing read-only and advisory tools for AnnSetu agents."""

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[import-not-found]

mcp = MCPServer("AnnSetu Assistant")


@mcp.tool()
def health_check() -> dict[str, str]:
    """Return the health status of the AnnSetu MCP server."""
    return {"status": "ok", "service": "AnnSetu MCP"}


if __name__ == "__main__":
    mcp.run()
