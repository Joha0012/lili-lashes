"""Private Vercel Blob proxy endpoint (/api/media) when Blob store is private."""

import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler

API_DIR = os.path.dirname(os.path.abspath(__file__))
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from _lib.http_utils import send_json
from _lib.storage import StorageError, StorageNotConfiguredError, fetch_private_blob


class handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        pathname = (params.get("path") or [""])[0].strip()

        if not pathname or not pathname.startswith("images/"):
            send_json(self, 400, {"error": "Ruta de imagen inválida."})
            return

        try:
            data, ctype = fetch_private_blob(pathname)
        except StorageNotConfiguredError as exc:
            send_json(self, 503, {"error": str(exc)})
            return
        except StorageError as exc:
            send_json(self, 404, {"error": str(exc)})
            return

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "public, max-age=86400")
        self.end_headers()
        self.wfile.write(data)
