from mcp.server import MCPServer

from tools import journeys, stations

mcp = MCPServer("Movibly")

stations.register(mcp)
journeys.register(mcp)


@mcp.tool()
def ping() -> str:
    """Checks if the movibly server is online."""
    return "The server is online!"


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        port=8001,
        host="127.0.0.1",
    )
