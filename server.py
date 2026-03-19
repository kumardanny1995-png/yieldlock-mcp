from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from data import build_brief_payload
from engine import LidoAgentEngine, ToolExecutionError


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
CONTRACT_PATH = ROOT / "contracts" / "YieldOnlyTreasury.sol"
ENGINE = LidoAgentEngine()


class DemoHandler(BaseHTTPRequestHandler):
    server_version = "LidoHackathon/0.1"

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path

        if path == "/api/brief":
            self._write_json(build_brief_payload())
            return
        if path == "/api/state":
            self._write_json(ENGINE.build_dashboard_payload())
            return
        if path == "/api/mcp/tools":
            self._write_json({"tools": ENGINE.list_tools()})
            return
        if path == "/api/contract":
            self._write_json(
                {
                    "path": "contracts/YieldOnlyTreasury.sol",
                    "source": CONTRACT_PATH.read_text(encoding="utf-8"),
                }
            )
            return
        if path == "/api/health":
            self._write_json({"ok": True})
            return

        self._serve_static(path)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        payload = self._read_json()

        try:
            if path == "/api/demo/run":
                result = ENGINE.run_winning_demo()
                self._write_json({"result": result, "state": ENGINE.build_dashboard_payload()})
                return

            if path == "/api/reset":
                ENGINE.reset()
                self._write_json(ENGINE.build_dashboard_payload())
                return

            if path == "/api/mcp/dry-run":
                actions = payload.get("actions") or [
                    {"name": "query_rewards"},
                    {
                        "name": "treasury_spend_yield",
                        "arguments": {
                            "wsteth_amount": 2.4,
                            "recipient": "0xOpsB0t0000000000000000000000000000000000",
                            "purpose": "Pay the autonomous ops budget without touching principal",
                        },
                    },
                    {"name": "monitor_vaults", "arguments": {"min_severity": 50}},
                ]
                result = ENGINE.call_tool("dry_run", {"actions": actions})
                self._write_json({"result": result, "state": ENGINE.build_dashboard_payload()})
                return

            if path == "/api/mcp/call":
                tool_name = payload.get("tool")
                arguments = payload.get("arguments", {})
                if not tool_name:
                    self._write_json({"error": "tool is required"}, status=HTTPStatus.BAD_REQUEST)
                    return
                result = ENGINE.call_tool(tool_name, arguments)
                self._write_json({"result": result, "state": ENGINE.build_dashboard_payload()})
                return

        except ToolExecutionError as exc:
            self._write_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        self._write_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def log_message(self, fmt: str, *args) -> None:
        return

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        if not raw.strip():
            return {}
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {}

    def _write_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, request_path: str) -> None:
        relative = "index.html" if request_path in {"", "/"} else request_path.lstrip("/")
        candidate = (STATIC_DIR / relative).resolve()

        if STATIC_DIR.resolve() not in candidate.parents and candidate != STATIC_DIR.resolve():
            self._write_json({"error": "Invalid path"}, status=HTTPStatus.BAD_REQUEST)
            return

        if not candidate.exists() or not candidate.is_file():
            self._write_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        body = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header(
            "Content-Type",
            f"{content_type}; charset=utf-8"
            if content_type.startswith("text/") or content_type.endswith("json")
            else content_type,
        )
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    host = "127.0.0.1"
    port = 8770
    server = ThreadingHTTPServer((host, port), DemoHandler)
    print(f"Lido hackathon demo running on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
