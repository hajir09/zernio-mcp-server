"""
Model Context Protocol (MCP) Stdio Server for Zernio.

Handles JSON-RPC 2.0 transport over stdin/stdout with strict stream isolation.
Guarantees zero log-pollution on stdout (all logs routed strictly to stderr),
ensuring flawless compatibility with Antigravity, Claude Desktop, Cursor, and Termux.
"""

import sys
import json
import logging
from typing import Dict, Any, Optional
from .config import ConfigManager
from .client import ZernioClient
from .tools import ZernioTools

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "zernio-mcp-server"
SERVER_VERSION = "1.0.0"

# Setup stderr-only logger
logger = logging.getLogger("zernio_mcp.server")


class StdioMCPServer:
    """Zero-dependency MCP Stdio Server implementation."""

    def __init__(self, config: Optional[ConfigManager] = None):
        self.config = config or ConfigManager()
        self.client = ZernioClient(
            api_key=self.config.get_api_key(),
            base_url=self.config.get_base_url(),
        )
        self.tools = ZernioTools(self.config, self.client)
        self.running = False

    def send_json(self, payload: Dict[str, Any]):
        """Write single JSON line directly to stdout with immediate flush."""
        try:
            line = json.dumps(payload, ensure_ascii=False) + "\n"
            sys.stdout.write(line)
            sys.stdout.flush()
        except Exception as e:
            logger.error(f"Failed to write to stdout: {e}", file=sys.stderr)

    def send_response(self, req_id: Any, result: Any):
        """Send standard JSON-RPC 2.0 success response."""
        self.send_json({
            "jsonrpc": "2.0",
            "id": req_id,
            "result": result,
        })

    def send_error(self, req_id: Any, code: int, message: str, data: Any = None):
        """Send standard JSON-RPC 2.0 error response."""
        err: Dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            err["data"] = data
        self.send_json({
            "jsonrpc": "2.0",
            "id": req_id,
            "error": err,
        })

    def handle_request(self, message: Dict[str, Any]):
        """Route incoming JSON-RPC request to appropriate protocol handler."""
        req_id = message.get("id")
        method = message.get("method", "")
        params = message.get("params") or {}

        # 1. Notifications (no id)
        if req_id is None:
            if method in ("notifications/initialized", "initialized"):
                logger.debug("Received client initialization notification.", file=sys.stderr)
            return

        # 2. Protocol: initialize
        if method == "initialize":
            self.send_response(
                req_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {
                        "tools": {
                            "listChanged": False,
                        },
                    },
                    "serverInfo": {
                        "name": SERVER_NAME,
                        "version": SERVER_VERSION,
                    },
                },
            )
            return

        # 3. Protocol: ping
        if method == "ping":
            self.send_response(req_id, {})
            return

        # 4. Protocol: tools/list
        if method in ("tools/list", "tools_list"):
            self.send_response(
                req_id,
                {
                    "tools": self.tools.get_definitions(),
                },
            )
            return

        # 5. Protocol: tools/call
        if method in ("tools/call", "tools_call"):
            tool_name = params.get("name")
            arguments = params.get("arguments") or {}

            if not tool_name:
                self.send_error(req_id, -32602, "Missing parameter 'name' for tools/call")
                return

            execution_result = self.tools.execute_tool(tool_name, arguments)
            self.send_response(req_id, execution_result)
            return

        # 6. Fallback: Unknown method
        logger.warning(f"Unknown RPC method requested: {method}", file=sys.stderr)
        self.send_error(req_id, -32601, f"Method '{method}' not found")

    def run(self):
        """Main stdio loop reading JSON-RPC requests from standard input."""
        self.running = True
        logger.info(f"Starting {SERVER_NAME} v{SERVER_VERSION} (stdio mode)...", file=sys.stderr)

        while self.running:
            try:
                line = sys.stdin.readline()
                if not line:
                    # EOF reached (client disconnected)
                    break

                stripped = line.strip()
                if not stripped:
                    continue

                try:
                    message = json.loads(stripped)
                except Exception as json_err:
                    logger.error(f"Malformed JSON-RPC received: {json_err}", file=sys.stderr)
                    self.send_error(None, -32700, "Parse error: invalid JSON received")
                    continue

                if isinstance(message, dict):
                    self.handle_request(message)

            except (KeyboardInterrupt, SystemExit):
                break
            except Exception as loop_err:
                logger.exception(f"Unexpected error in server loop: {loop_err}", file=sys.stderr)

        self.running = False
        logger.info(f"{SERVER_NAME} stopped cleanly.", file=sys.stderr)
