# Project context

The repository registers MCP tools in four domain modules under server/tools/. server/app.py builds the server, and mcp.list_tools() returns each tool's name, description and input schema the way FastMCP's introspection does. It runs with the standard library in development.

The hand-written docs-mintlify/reference/mcp-tools.mdx contains stale tool names and counts. CI runs .github/workflows/ci.yml.
