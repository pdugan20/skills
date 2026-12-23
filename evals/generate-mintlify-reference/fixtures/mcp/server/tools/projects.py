from server.app import mcp


@mcp.tool("projects")
def create_project(name: str, template: str = "blank") -> dict:
    """Create a project from a template."""


@mcp.tool("projects")
def archive_project(project_id: str) -> dict:
    """Archive a project so it no longer appears in lists."""
