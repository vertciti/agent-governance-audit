"""Read-only MCP wrapper: stdio JSON-RPC 2.0, standard library only.

Two tools, both read-only:
  audit_url    run the public-signal audit against one http(s) origin
  list_checks  return the check registry and criteria version

There is deliberately no tool that writes, posts, registers, or contacts
anyone. The audit itself is GET-only and honours robots.txt.
"""
from __future__ import annotations

import json
import sys

from .audit import audit
from .registry import CHECKS, CRITERIA_VERSION

TOOLS = [
    {
        "name": "audit_url",
        "description": ("Audit one website's public agent-governance signals "
                        "(identity, authorization/mandate, audit trail, revocation "
                        "and responsibility, plus a discovery baseline). Read-only: "
                        "GET only, robots.txt honoured, no endpoint probing. Returns "
                        "PASS/FAIL/NO_READ per check with evidence pointers and "
                        "coverage; no total score."),
        "inputSchema": {
            "type": "object",
            "properties": {"url": {"type": "string",
                                   "description": "Site origin, e.g. https://example.com"}},
            "required": ["url"],
        },
    },
    {
        "name": "list_checks",
        "description": "List every check with its signal, fetch path, criterion and NO_READ conditions.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def call_tool(name: str, arguments: dict, fetcher=None) -> dict:
    if name == "list_checks":
        return {"criteria_version": CRITERIA_VERSION, "checks": CHECKS}
    if name == "audit_url":
        url = (arguments or {}).get("url")
        if not url:
            raise ValueError("audit_url requires 'url'")
        return audit(url, fetcher=fetcher)
    raise ValueError(f"unknown tool: {name}")


def handle(message: dict, fetcher=None) -> dict | None:
    method, mid = message.get("method"), message.get("id")
    if mid is None:  # notification
        return None
    try:
        if method == "initialize":
            result = {
                "protocolVersion": (message.get("params") or {}).get(
                    "protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "agent-governance-audit", "version": "0.1.0"},
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            params = message.get("params") or {}
            payload = call_tool(params.get("name", ""), params.get("arguments") or {},
                                fetcher=fetcher)
            result = {"content": [{"type": "text",
                                   "text": json.dumps(payload, indent=2)}],
                      "isError": False}
        else:
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32601, "message": f"method not found: {method}"}}
    except Exception as exc:
        return {"jsonrpc": "2.0", "id": mid,
                "error": {"code": -32602, "message": f"{type(exc).__name__}: {exc}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def serve(stdin=None, stdout=None) -> int:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except Exception:
            continue
        response = handle(message)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
    return 0
