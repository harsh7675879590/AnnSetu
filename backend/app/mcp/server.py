"""FastMCP server exposing read-only and advisory tools for AnnSetu agents."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("AnnSetu Assistant")


@mcp.tool()
def health_check() -> dict[str, str]:
    """Return the health status of the AnnSetu MCP server."""
    return {"status": "ok", "service": "AnnSetu MCP"}


if __name__ == "__main__":
    mcp.run()
