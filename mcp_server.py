from __future__ import annotations

import json
import sys
from typing import Any

from engine import LidoAgentEngine


ENGINE = LidoAgentEngine()
PROTOCOL_VERSION = "2025-06-18"


def read_message() -> dict[str, Any] | None:
    headers: dict[str, str] = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        if line in {b"\r\n", b"\n"}:
            break
        key, value = line.decode("utf-8").split(":", 1)
        headers[key.strip().lower()] = value.strip()

    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None

    body = sys.stdin.buffer.read(length)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))


def write_message(payload: dict[str, Any]) -> None:
    body = json.dumps(payload).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def respond_ok(request_id: Any, result: dict[str, Any]) -> None:
    write_message({"jsonrpc": "2.0", "id": request_id, "result": result})


def respond_error(request_id: Any, code: int, message: str) -> None:
    write_message({"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}})


def handle_request(message: dict[str, Any]) -> None:
    request_id = message.get("id")
    method = message.get("method")
    params = message.get("params", {})

    if method == "initialize":
        respond_ok(
            request_id,
            {
                "protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "yieldlock-mcp", "version": "0.1.0"},
                "instructions": (
                    "Use dry_run before treasury_spend_yield when handling real capital. "
                    "This server also exposes plain-language Lido vault alerts."
                ),
            },
        )
        return

    if method == "notifications/initialized":
        return

    if method == "ping":
        respond_ok(request_id, {"ok": True})
        return

    if method == "tools/list":
        respond_ok(request_id, {"tools": ENGINE.list_tools()})
        return

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})
        if not name:
            respond_error(request_id, -32602, "Tool name is required.")
            return
        result = ENGINE.mcp_result(name, arguments)
        respond_ok(request_id, result)
        return

    respond_error(request_id, -32601, f"Method not found: {method}")


def main() -> None:
    while True:
        message = read_message()
        if message is None:
            break
        try:
            handle_request(message)
        except Exception as exc:  # pragma: no cover
            respond_error(message.get("id"), -32000, str(exc))


if __name__ == "__main__":
    main()
