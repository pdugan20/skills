from server.app import mcp


@mcp.tool("search")
def search_documents(query: str, include_archived: bool = False) -> dict:
    """Search documents by title and content."""
