from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .errors import InvalidParamsError

ToolHandler = Callable[[dict[str, Any]], dict[str, Any]]
ResourceHandler = Callable[[str], dict[str, Any]]


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    handler: ToolHandler


@dataclass(frozen=True)
class Resource:
    uri: str
    description: str
    handler: ResourceHandler


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, name: str, description: str, handler: ToolHandler) -> None:
        self._tools[name] = Tool(name=name, description=description, handler=handler)

    def list(self) -> list[dict[str, str]]:
        return [{"name": t.name, "description": t.description} for t in self._tools.values()]

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        tool = self._tools.get(name)
        if tool is None:
            raise InvalidParamsError(f"Unknown tool: {name}")
        return tool.handler(arguments)


class ResourceRegistry:
    def __init__(self) -> None:
        self._resources: dict[str, Resource] = {}

    def register(self, uri: str, description: str, handler: ResourceHandler) -> None:
        self._resources[uri] = Resource(uri=uri, description=description, handler=handler)

    def list(self) -> list[dict[str, str]]:
        return [{"uri": r.uri, "description": r.description} for r in self._resources.values()]

    def read(self, uri: str) -> dict[str, Any]:
        resource = self._resources.get(uri)
        if resource is None:
            raise InvalidParamsError(f"Unknown resource: {uri}")
        return resource.handler(uri)
