from __future__ import annotations

from dataclasses import dataclass


@dataclass
class McpError(Exception):
    code: int
    message: str


class InvalidParamsError(McpError):
    def __init__(self, message: str = "Invalid params") -> None:
        super().__init__(-32602, message)


class PermissionDeniedError(McpError):
    def __init__(self, message: str = "Permission denied") -> None:
        super().__init__(-32003, message)


class UpstreamTimeoutError(McpError):
    def __init__(self, message: str = "Upstream timeout") -> None:
        super().__init__(-32004, message)


def error_response(error: Exception, request_id: int | str | None, trace_id: str) -> dict:
    if isinstance(error, ValueError):
        error = InvalidParamsError(str(error))

    if isinstance(error, McpError):
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": error.code,
                "message": error.message,
                "data": {"trace_id": trace_id},
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {
            "code": -32603,
            "message": "Internal error",
            "data": {"trace_id": trace_id},
        },
    }
