from .main import mcp


def main() -> None:
    """Start the Remote MCP Server."""

    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()