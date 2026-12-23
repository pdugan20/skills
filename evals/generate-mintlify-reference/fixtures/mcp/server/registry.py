"""Minimal tool registry with the same introspection shape as FastMCP's list_tools()."""

import inspect


class ToolRegistry:
    def __init__(self, name: str):
        self.name = name
        self._tools = []

    def tool(self, domain: str):
        def register(function):
            self._tools.append((domain, function))
            return function
        return register

    def list_tools(self) -> list[dict]:
        tools = []
        for domain, function in self._tools:
            properties = {}
            required = []
            for parameter in inspect.signature(function).parameters.values():
                json_type = {int: "integer", bool: "boolean"}.get(parameter.annotation, "string")
                properties[parameter.name] = {"type": json_type}
                if parameter.default is inspect.Parameter.empty:
                    required.append(parameter.name)
            tools.append({
                "name": function.__name__,
                "description": inspect.getdoc(function) or "",
                "domain": domain,
                "inputSchema": {"type": "object", "properties": properties, "required": required},
            })
        return tools
