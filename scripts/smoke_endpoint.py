#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

URL = "https://prototipodev.crpro.com.br/api/mcp"
BODY = json.dumps(
    {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "skill-crm-smoke", "version": "1.0"},
        },
    }
).encode()
request = urllib.request.Request(
    URL,
    data=BODY,
    headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
    method="POST",
)
try:
    with urllib.request.urlopen(request, timeout=20) as response:
        status = response.status
        final_url = response.url
except urllib.error.HTTPError as exc:
    status = exc.code
    final_url = exc.url
except Exception as exc:
    print(f"ERRO: endpoint indisponível: {type(exc).__name__}: {exc}")
    sys.exit(1)

if status == 404:
    print(f"ERRO: endpoint MCP não existe: {final_url} → 404")
    sys.exit(1)
if status not in {200, 400, 401, 403, 406, 415, 422}:
    print(f"ERRO: status inesperado: {final_url} → {status}")
    sys.exit(1)
print(f"OK: rota MCP responde a POST ({status}); autenticação não foi enviada")
