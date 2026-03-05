from __future__ import annotations

import json
import logging
import sys
import uuid
from typing import Any

from .errors import (
    InvalidParamsError,
    PermissionDeniedError,
    UpstreamTimeoutError,
    error_response,
)
from .registry import ResourceRegistry, ToolRegistry

logger = logging.getLogger("ot_mcp_server")


class McpServer:
    def __init__(self, tool_registry: ToolRegistry, resource_registry: ResourceRegistry) -> None:
        self.tool_registry = tool_registry
        self.resource_registry = resource_registry

    def handle_request(self, request: dict[str, Any]) -> dict[str, Any]:
        request_id = request.get("id")
        method = request.get("method")
        params = request.get("params", {})
        trace_id = str(uuid.uuid4())

        logger.info(
            "mcp_request_received",
            extra={"trace_id": trace_id, "method": method},
        )

        try:
            if method == "tools/list":
                result = {"tools": self.tool_registry.list()}
            elif method == "tools/call":
                name = params.get("name")
                arguments = params.get("arguments", {})
                if not name:
                    raise InvalidParamsError("Tool name is required")
                result = {"content": self.tool_registry.call(name, arguments)}
            elif method == "resources/list":
                result = {"resources": self.resource_registry.list()}
            elif method == "resources/read":
                uri = params.get("uri")
                if not uri:
                    raise InvalidParamsError("Resource uri is required")
                result = {"contents": self.resource_registry.read(uri)}
            else:
                raise InvalidParamsError(f"Unsupported method: {method}")

            logger.info(
                "mcp_request_succeeded",
                extra={"trace_id": trace_id, "method": method},
            )
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except Exception as exc:  # mapped to MCP error envelope
            response = error_response(exc, request_id, trace_id)
            logger.warning(
                "mcp_request_failed",
                extra={
                    "trace_id": trace_id,
                    "method": method,
                    "error_code": response["error"]["code"],
                },
            )
            return response

    def serve_stdio(self) -> None:
        logger.info("mcp_server_started")
        for raw_line in sys.stdin:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                request = json.loads(raw_line)
            except json.JSONDecodeError:
                trace_id = str(uuid.uuid4())
                sys.stdout.write(
                    json.dumps(error_response(InvalidParamsError("Malformed JSON"), None, trace_id)) + "\n"
                )
                sys.stdout.flush()
                continue

            response = self.handle_request(request)
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


__all__ = [
    "InvalidParamsError",
    "PermissionDeniedError",
    "UpstreamTimeoutError",
    "McpServer",
]
