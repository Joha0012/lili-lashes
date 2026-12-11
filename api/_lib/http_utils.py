"""HTTP request/response utilities for Vercel Python serverless handlers."""

import json
from typing import Any, Optional


def is_https_request(headers) -> bool:
    """Detect whether the incoming request arrived over HTTPS."""
    if not headers:
        return False
    proto = (headers.get("X-Forwarded-Proto") or "").lower()
    return proto == "https"


def read_json_body(handler, max_bytes: int = 6 * 1024 * 1024) -> tuple[Optional[dict], Optional[str]]:
    """Parse JSON request body with size safety."""
    raw_len = handler.headers.get("Content-Length")
    try:
        length = int(raw_len) if raw_len else 0
    except ValueError:
        return None, "Encabezado Content-Length inválido."
    if length <= 0:
        return {}, None
    if length > max_bytes:
        return None, "El archivo o solicitud excede el tamaño máximo permitido (6 MB)."
    body = handler.rfile.read(length)
    try:
        data = json.loads(body.decode("utf-8"))
    except Exception:
        return None, "Formato JSON inválido."
    if not isinstance(data, dict):
        return None, "Se esperaba un objeto JSON."
    return data, None


def send_json(
    handler,
    status_code: int,
    payload: Any,
    extra_headers: Optional[list[tuple[str, str]]] = None,
) -> None:
    """Send a JSON response with no-store caching."""
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(encoded)))
    handler.send_header("Cache-Control", "no-store, max-age=0")
    if extra_headers:
        for key, value in extra_headers:
            handler.send_header(key, value)
    handler.end_headers()
    handler.wfile.write(encoded)
