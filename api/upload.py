"""Image upload endpoint (/api/upload) for Lili Lashes admin."""

import base64
import os
import sys
from http.server import BaseHTTPRequestHandler

API_DIR = os.path.dirname(os.path.abspath(__file__))
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from _lib.auth import extract_session_from_headers
from _lib.http_utils import read_json_body, send_json
from _lib.storage import (
    StorageError,
    StorageNotConfiguredError,
    upload_image,
)


class handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_POST(self):
        session = extract_session_from_headers(self.headers)
        if not session:
            send_json(self, 401, {"error": "Sesión no autorizada. Inicia sesión."})
            return

        body, err = read_json_body(self, max_bytes=6 * 1024 * 1024)
        if err:
            send_json(self, 400, {"error": err})
            return

        filename = str(body.get("filename") or "imagen.jpg")
        content_type = str(body.get("contentType") or "")
        data_b64 = str(body.get("dataBase64") or "")

        if "," in data_b64 and data_b64.startswith("data:"):
            header, data_b64 = data_b64.split(",", 1)
            if not content_type and ";" in header:
                content_type = header[5:].split(";", 1)[0]

        if not data_b64:
            send_json(self, 400, {"error": "No se recibió el contenido de la imagen."})
            return

        try:
            raw_bytes = base64.b64decode(data_b64, validate=True)
        except Exception:
            send_json(self, 400, {"error": "Contenido base64 inválido."})
            return

        try:
            url = upload_image(filename, raw_bytes, content_type)
        except StorageNotConfiguredError as exc:
            send_json(self, 503, {"error": str(exc)})
            return
        except StorageError as exc:
            send_json(self, 400, {"error": str(exc)})
            return
        except Exception as exc:
            send_json(self, 500, {"error": f"Error al subir imagen: {exc}"})
            return

        send_json(self, 200, {"ok": True, "url": url})
