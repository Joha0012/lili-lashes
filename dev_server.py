"""Local development server that mirrors Vercel routing for public/ and api/*.py."""

import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT_DIR / "public"
API_DIR = ROOT_DIR / "api"


def _load_local_env() -> None:
    """Load .env or .env.local variables for local development if present."""
    for env_name in (".env", ".env.local"):
        env_path = ROOT_DIR / env_name
        if not env_path.exists():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val


_load_local_env()

if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from auth import handler as AuthHandler
from config import handler as ConfigHandler
from media import handler as MediaHandler
from upload import handler as UploadHandler

API_ROUTES = {
    "/api/auth": AuthHandler,
    "/api/config": ConfigHandler,
    "/api/upload": UploadHandler,
    "/api/media": MediaHandler,
}


class LocalVercelHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def _dispatch_api(self, method: str) -> bool:
        path = urlparse(self.path).path
        handler_cls = API_ROUTES.get(path)
        if not handler_cls:
            return False
        fn = getattr(handler_cls, f"do_{method}", None)
        if not fn:
            self.send_error(405, "Method Not Allowed")
            return True
        fn(self)
        return True

    def do_GET(self):
        if self._dispatch_api("GET"):
            return
        parsed = urlparse(self.path)
        if parsed.path == "/admin":
            self.path = "/admin.html"
        elif parsed.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self):
        if not self._dispatch_api("POST"):
            self.send_error(404, "Not Found")

    def do_PUT(self):
        if not self._dispatch_api("PUT"):
            self.send_error(404, "Not Found")


def main() -> None:
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), LocalVercelHandler)
    print(f"Lili Lashes listo en http://127.0.0.1:{port}")
    print(f"Panel Admin en      http://127.0.0.1:{port}/admin")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")


if __name__ == "__main__":
    main()
