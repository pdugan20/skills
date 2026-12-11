from server.app import mcp


@mcp.tool("users")
def invite_user(email: str, role: str = "member") -> dict:
    """Invite someone to the workspace by email."""


@mcp.tool("users")
def list_members(limit: int = 50) -> dict:
    """List workspace members."""
