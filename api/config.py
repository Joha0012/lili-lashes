"""Site configuration endpoint (/api/config) for prices, services, and images."""

import os
import sys
from http.server import BaseHTTPRequestHandler

API_DIR = os.path.dirname(os.path.abspath(__file__))
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from _lib.auth import extract_session_from_headers
from _lib.defaults import get_default_config
from _lib.http_utils import read_json_body, send_json
from _lib.storage import (
    StorageError,
    StorageNotConfiguredError,
    get_config,
    save_config,
)


class handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        config = get_config()
        send_json(self, 200, config)

    def do_PUT(self):
        session = extract_session_from_headers(self.headers)
        if not session:
            send_json(self, 401, {"error": "Sesión no autorizada. Inicia sesión."})
            return

        body, err = read_json_body(self, max_bytes=512 * 1024)
        if err:
            send_json(self, 400, {"error": err})
            return

        try:
            saved = save_config(body)
        except StorageNotConfiguredError as exc:
            send_json(self, 503, {"error": str(exc)})
            return
        except StorageError as exc:
            send_json(self, 500, {"error": str(exc)})
            return

        send_json(self, 200, {"ok": True, "config": saved})

    def do_POST(self):
        session = extract_session_from_headers(self.headers)
        if not session:
            send_json(self, 401, {"error": "Sesión no autorizada. Inicia sesión."})
            return

        body, err = read_json_body(self, max_bytes=32 * 1024)
        if err:
            send_json(self, 400, {"error": err})
            return

        action = (body.get("action") or "").strip().lower()
        if action != "reset":
            send_json(self, 400, {"error": "Acción no válida."})
            return

        try:
            saved = save_config(get_default_config())
        except StorageNotConfiguredError as exc:
            send_json(self, 503, {"error": str(exc)})
            return
        except StorageError as exc:
            send_json(self, 500, {"error": str(exc)})
            return

        send_json(self, 200, {"ok": True, "config": saved})
