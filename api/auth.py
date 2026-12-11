"""Authentication endpoint (/api/auth) for Lili Lashes admin."""

import os
import sys
from http.server import BaseHTTPRequestHandler

API_DIR = os.path.dirname(os.path.abspath(__file__))
if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from _lib.auth import (
    build_clear_cookie,
    build_session_cookie,
    create_session_token,
    extract_session_from_headers,
    is_credentials_configured,
    is_using_default_credentials,
    verify_credentials,
)
from _lib.http_utils import is_https_request, read_json_body, send_json
from _lib.storage import get_storage_status


class handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        configured = is_credentials_configured()
        session = extract_session_from_headers(self.headers)
        if not session:
            send_json(
                self,
                200,
                {
                    "authenticated": False,
                    "credentialsConfigured": configured,
                    "storage": get_storage_status(),
                },
            )
            return

        send_json(
            self,
            200,
            {
                "authenticated": True,
                "credentialsConfigured": configured,
                "user": session.get("u", ""),
                "usingDefaultPassword": is_using_default_credentials(),
                "storage": get_storage_status(),
            },
        )

    def do_POST(self):
        body, err = read_json_body(self, max_bytes=32 * 1024)
        if err:
            send_json(self, 400, {"error": err})
            return

        action = (body.get("action") or "login").strip().lower()
        https = is_https_request(self.headers)

        if action == "logout":
            send_json(
                self,
                200,
                {"ok": True, "authenticated": False},
                extra_headers=[("Set-Cookie", build_clear_cookie(https))],
            )
            return

        if not is_credentials_configured():
            send_json(
                self,
                503,
                {
                    "error": (
                        "Acceso no configurado. Define ADMIN_USER y ADMIN_PASSWORD "
                        "en las variables de entorno de Vercel (o en .env local)."
                    )
                },
            )
            return

        username = str(body.get("username") or "")
        password = str(body.get("password") or "")
        if not username.strip() or not password:
            send_json(self, 400, {"error": "Ingresa usuario y contraseña."})
            return

        if not verify_credentials(username, password):
            send_json(self, 401, {"error": "Usuario o contraseña incorrectos."})
            return

        token = create_session_token(username.strip())
        send_json(
            self,
            200,
            {
                "ok": True,
                "authenticated": True,
                "credentialsConfigured": True,
                "user": username.strip(),
                "usingDefaultPassword": is_using_default_credentials(),
                "storage": get_storage_status(),
            },
            extra_headers=[("Set-Cookie", build_session_cookie(token, https))],
        )
