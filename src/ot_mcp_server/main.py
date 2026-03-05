from __future__ import annotations

from typing import Any

from ot_mcp_server.config import Settings
from ot_mcp_server.logging_utils import setup_logging
from ot_mcp_server.mcp.errors import PermissionDeniedError, UpstreamTimeoutError
from ot_mcp_server.mcp.registry import ResourceRegistry, ToolRegistry
from ot_mcp_server.mcp.server import McpServer


def build_server() -> McpServer:
    settings = Settings.from_env()

    tools = ToolRegistry()
    resources = ResourceRegistry()

    def health_tool(_: dict[str, Any]) -> dict[str, Any]:
        return {
            "status": "ok",
            "api_base_url": settings.ot_ti_api_base_url,
            "timeout_ms": settings.request_timeout_ms,
        }

    def threat_lookup_tool(arguments: dict[str, Any]) -> dict[str, Any]:
        ioc = arguments.get("ioc")
        if not ioc:
            raise ValueError("ioc is required")
        if not settings.ot_ti_api_key:
            raise PermissionDeniedError("Missing OT_TI_API_KEY")
        if arguments.get("simulate_timeout"):
            raise UpstreamTimeoutError("OT TI upstream request timed out")
        return {"ioc": ioc, "verdict": "unknown", "source": settings.ot_ti_api_base_url}

    tools.register("health_check", "Return service health and runtime config snapshot", health_tool)
    tools.register("threat_lookup", "Lookup OT threat intelligence for an IOC", threat_lookup_tool)

    def server_info_resource(_: str) -> dict[str, Any]:
        return {
            "server": "ot-mcp-server",
            "base_url": settings.ot_ti_api_base_url,
            "timeout_ms": settings.request_timeout_ms,
        }

    resources.register("ot://server/info", "Basic server metadata", server_info_resource)

    return McpServer(tool_registry=tools, resource_registry=resources)


def main() -> None:
    setup_logging()
    server = build_server()
    server.serve_stdio()


if __name__ == "__main__":
    main()
