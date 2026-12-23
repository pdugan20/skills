from server.registry import ToolRegistry

mcp = ToolRegistry("acme")

from server.tools import billing, projects, search, users  # noqa: E402,F401  registers the tools
