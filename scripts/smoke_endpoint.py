#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from typing import NoReturn
from urllib.parse import urlparse

URL = "https://prototipodev.crpro.com.br/api/mcp"
EXPECTED = urlparse(URL)
BODY = json.dumps(
    {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "skill-crm-smoke", "version": "2.0"},
        },
    }
).encode()


def abort(message: str) -> NoReturn:
    print(f"ERRO: {message}")
    raise SystemExit(1)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def is_mcp_payload(raw: bytes, content_type: str) -> bool:
    if "text/event-stream" in content_type:
        for line in raw.decode("utf-8", errors="ignore").splitlines():
            if not line.startswith("data:"):
                continue
            try:
                payload = json.loads(line.removeprefix("data:").strip())
            except json.JSONDecodeError:
                continue
            if isinstance(payload, dict) and payload.get("jsonrpc") == "2.0":
                return True
        return False

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return False
    return (
        isinstance(payload, dict)
        and payload.get("jsonrpc") == "2.0"
        and ("result" in payload or "error" in payload)
    )


request = urllib.request.Request(
    URL,
    data=BODY,
    headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "Hermes-Agent-Skill-Smoke/2.0",
    },
    method="POST",
)

opener = urllib.request.build_opener(NoRedirect)

try:
    with opener.open(request, timeout=20) as response:
        status = response.status
        final_url = response.url
        content_type = response.headers.get("Content-Type", "").lower()
        raw = response.read(65_536)
except urllib.error.HTTPError as exc:
    status = exc.code
    final_url = exc.url
    content_type = exc.headers.get("Content-Type", "").lower()
    raw = exc.read(65_536)
except Exception as exc:
    abort(f"endpoint indisponível: {type(exc).__name__}: {exc}")

actual = urlparse(final_url)
if (
    actual.scheme,
    actual.netloc,
    actual.path,
    actual.params,
    actual.query,
    actual.fragment,
) != (
    EXPECTED.scheme,
    EXPECTED.netloc,
    EXPECTED.path,
    EXPECTED.params,
    EXPECTED.query,
    EXPECTED.fragment,
):
    abort(f"redirecionamento inesperado: {final_url}")
if actual.scheme != "https":
    abort("endpoint final não usa HTTPS")
if "application/json" not in content_type and "text/event-stream" not in content_type:
    abort(f"Content-Type inesperado: {content_type or '<ausente>'}")

if status == 200:
    if not is_mcp_payload(raw, content_type):
        abort("status 200 sem envelope JSON-RPC/SSE reconhecível")
    print("OK: endpoint exato respondeu com envelope MCP reconhecível")
    sys.exit(0)

if status not in {401, 403}:
    abort(f"status inesperado no endpoint exato: {status}")

try:
    error_payload = json.loads(raw)
except json.JSONDecodeError:
    abort(f"rejeição {status} sem JSON estruturado")
if not isinstance(error_payload, dict):
    abort(f"rejeição {status} sem objeto JSON")
recognized_error_fields = {"error", "detail", "title", "error_code", "jsonrpc", "status"}
if not recognized_error_fields.intersection(error_payload):
    abort(f"rejeição {status} sem campos de erro reconhecíveis")
if "status" in error_payload and error_payload["status"] != status:
    abort("status HTTP diverge do status informado no JSON")

print(
    f"OK: rota HTTPS exata respondeu com rejeição JSON estruturada ({status}); "
    "identidade MCP autenticada deve ser verificada com `hermes mcp test crpro`"
)
