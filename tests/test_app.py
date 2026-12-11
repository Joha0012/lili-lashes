"""End-to-end tests for Lili Lashes serverless handlers and local dev server."""

import base64
import io
import json
import sys
from http.cookies import SimpleCookie
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
if str(ROOT_DIR / "api") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "api"))

import dev_server
from _lib import storage

# 1x1 transparent PNG
PNG_1X1_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


class _FakeHeaders(dict):
    def get(self, key, default=None):
        for k, v in self.items():
            if k.lower() == key.lower():
                return v
        return default

    def get_all(self, key, default=None):
        return [v for k, v in self.items() if k.lower() == key.lower()] or (default or [])


class _FakeHandler:
    """In-memory stand-in for BaseHTTPRequestHandler to exercise api/*.py handlers."""

    def __init__(self, method: str, path: str, body: bytes = b"", headers: dict | None = None):
        self.command = method
        self.path = path
        self.headers = _FakeHeaders(headers or {})
        if body:
            self.headers["Content-Length"] = str(len(body))
        self.rfile = io.BytesIO(body)
        self.wfile = io.BytesIO()
        self.status_code = None
        self.response_headers: list[tuple[str, str]] = []

    def send_response(self, code, message=None):
        self.status_code = code

    def send_header(self, key, value):
        self.response_headers.append((key, value))

    def end_headers(self):
        return

    def send_error(self, code, message=None):
        self.status_code = code


def _call_api(method: str, path: str, body=None, cookie_header: str = ""):
    raw_body = json.dumps(body).encode("utf-8") if body is not None else b""
    headers = {"Content-Type": "application/json"}
    if cookie_header:
        headers["Cookie"] = cookie_header
    fake = _FakeHandler(method, path, raw_body, headers)
    dispatched = dev_server.LocalVercelHandler._dispatch_api(fake, method)
    assert dispatched is True
    raw_out = fake.wfile.getvalue()
    payload = json.loads(raw_out.decode("utf-8")) if raw_out else {}
    return fake.status_code, payload, fake.response_headers


def _extract_cookie_header(resp_headers: list[tuple[str, str]]) -> str:
    jar = SimpleCookie()
    for k, v in resp_headers:
        if k.lower() == "set-cookie":
            jar.load(v)
    return "; ".join(f"{name}={morsel.value}" for name, morsel in jar.items() if morsel.value)


@pytest.fixture()
def isolated_storage(tmp_path, monkeypatch):
    """Isolate local JSON/upload storage and synthetic test credentials in tmp_path."""
    data_file = tmp_path / "site-config.json"
    uploads_dir = tmp_path / "uploads"
    monkeypatch.setattr(storage, "LOCAL_DATA_FILE", data_file)
    monkeypatch.setattr(storage, "LOCAL_UPLOADS_DIR", uploads_dir)
    monkeypatch.setenv("ADMIN_USER", "test-admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "test-secret-pass-123")
    monkeypatch.setenv("SESSION_SECRET", "test-session-secret-key")
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.delenv("VERCEL_ENV", raising=False)
    monkeypatch.delenv("BLOB_READ_WRITE_TOKEN", raising=False)
    monkeypatch.delenv("UPSTASH_REDIS_REST_URL", raising=False)
    monkeypatch.delenv("KV_REST_API_URL", raising=False)
    return tmp_path


def test_static_pages_and_vercel_files_exist():
    index_html = (ROOT_DIR / "public" / "index.html").read_text(encoding="utf-8")
    admin_html = (ROOT_DIR / "public" / "admin.html").read_text(encoding="utf-8")
    vercel_json = json.loads((ROOT_DIR / "vercel.json").read_text(encoding="utf-8"))

    assert "Lili Lashes" in index_html
    assert "/api/config" in index_html
    assert 'data-img-slot="hero"' in index_html
    assert 'id="servicesGrid"' in index_html
    assert 'id="paymentMethodsGrid"' in index_html
    assert 'id="certificatesGrid"' in index_html

    assert "Lili Lashes Admin" in admin_html
    assert "/api/auth" in admin_html
    assert "/api/config" in admin_html
    assert "/api/upload" in admin_html
    assert 'data-tab="payments"' in admin_html
    assert "adminPaymentMethodsList" in admin_html
    assert 'data-tab="certificates"' in admin_html
    assert "adminCertificatesList" in admin_html

    assert vercel_json["cleanUrls"] is True


def test_auth_and_protection(isolated_storage):
    # Unauthenticated check
    status, data, _ = _call_api("GET", "/api/auth")
    assert status == 200
    assert data["authenticated"] is False

    # Protected endpoints reject unauthenticated calls
    status, _, _ = _call_api("PUT", "/api/config", body={})
    assert status == 401
    status, _, _ = _call_api(
        "POST",
        "/api/upload",
        body={"filename": "x.png", "contentType": "image/png", "dataBase64": PNG_1X1_B64},
    )
    assert status == 401

    # Wrong password rejected
    status, _, _ = _call_api(
        "POST",
        "/api/auth",
        body={"action": "login", "username": "test-admin", "password": "wrong"},
    )
    assert status == 401

    # Valid login sets HttpOnly signed cookie
    status, data, resp_headers = _call_api(
        "POST",
        "/api/auth",
        body={"action": "login", "username": "test-admin", "password": "test-secret-pass-123"},
    )
    assert status == 200
    assert data["authenticated"] is True
    cookie_header = _extract_cookie_header(resp_headers)
    assert "lililashes_session=" in cookie_header

    # Session check works
    status, data, _ = _call_api("GET", "/api/auth", cookie_header=cookie_header)
    assert status == 200
    assert data["authenticated"] is True
    assert data["user"] == "test-admin"

    # Tampered cookie fails
    status, data, _ = _call_api(
        "GET", "/api/auth", cookie_header="lililashes_session=fake.payload"
    )
    assert status == 200
    assert data["authenticated"] is False

    # Logout clears cookie
    status, data, logout_headers = _call_api(
        "POST", "/api/auth", body={"action": "logout"}, cookie_header=cookie_header
    )
    assert status == 200
    assert data["authenticated"] is False
    assert any(
        k.lower() == "set-cookie" and "Max-Age=0" in v for k, v in logout_headers
    )


def test_update_prices_upload_image_and_reset(isolated_storage):
    tmp_path = isolated_storage

    # Login
    status, _, resp_headers = _call_api(
        "POST",
        "/api/auth",
        body={"action": "login", "username": "test-admin", "password": "test-secret-pass-123"},
    )
    assert status == 200
    cookie_header = _extract_cookie_header(resp_headers)

    # Reject non-image upload
    status, err, _ = _call_api(
        "POST",
        "/api/upload",
        body={
            "filename": "test.txt",
            "contentType": "text/plain",
            "dataBase64": base64.b64encode(b"hello").decode("ascii"),
        },
        cookie_header=cookie_header,
    )
    assert status == 400
    assert "Formato no soportado" in err["error"]

    # Upload valid PNG
    status, up, _ = _call_api(
        "POST",
        "/api/upload",
        body={
            "filename": "hero-nueva.png",
            "contentType": "image/png",
            "dataBase64": PNG_1X1_B64,
        },
        cookie_header=cookie_header,
    )
    assert status == 200
    assert up["url"].startswith("/uploads/")
    uploaded_files = list((tmp_path / "uploads").glob("*-hero-nueva.png"))
    assert len(uploaded_files) == 1

    # Read current config, modify price, hero image URL, and payment methods
    status, cfg, _ = _call_api("GET", "/api/config")
    assert status == 200
    assert cfg["services"][0]["price"] == "$25"
    assert len(cfg["paymentMethods"]) == 4
    assert cfg["cashPayment"]["enabled"] is True

    cfg["services"][0]["price"] = "$32"
    cfg["images"]["hero"]["url"] = up["url"]
    cfg["paymentMethods"][0]["fields"][1]["value"] = "0414-9998877"
    cfg["paymentMethods"][0]["copyValue"] = "0414-9998877"
    cfg["paymentMethods"].append(
        {
            "id": "zelle",
            "name": "Zelle",
            "icon": "attach_money",
            "enabled": True,
            "fields": [{"label": "Correo", "value": "pagos@lililashes.com", "mono": False}],
            "copyValue": "pagos@lililashes.com",
            "copyLabel": "Copiar Zelle",
        }
    )
    cfg["cashPayment"]["description"] = "Solo billetes en buen estado."
    cfg["certificates"].append(
        {
            "id": "cert-nuevo",
            "title": "Master en Efecto Foxy",
            "institution": "Academy Pro",
            "year": "2026",
            "description": "Diseño foxy eye avanzado.",
            "imageUrl": up["url"],
            "enabled": True,
        }
    )

    status, saved_resp, _ = _call_api(
        "PUT", "/api/config", body=cfg, cookie_header=cookie_header
    )
    assert status == 200
    assert saved_resp["config"]["services"][0]["price"] == "$32"
    assert saved_resp["config"]["images"]["hero"]["url"] == up["url"]
    assert saved_resp["config"]["paymentMethods"][0]["fields"][1]["value"] == "0414-9998877"
    assert saved_resp["config"]["paymentMethods"][-1]["name"] == "Zelle"
    assert saved_resp["config"]["cashPayment"]["description"] == "Solo billetes en buen estado."
    assert saved_resp["config"]["certificates"][-1]["title"] == "Master en Efecto Foxy"
    assert saved_resp["config"]["certificates"][-1]["imageUrl"] == up["url"]

    # Verify public GET reflects changes
    status, fresh_cfg, _ = _call_api("GET", "/api/config")
    assert status == 200
    assert fresh_cfg["services"][0]["price"] == "$32"
    assert fresh_cfg["images"]["hero"]["url"] == up["url"]
    assert len(fresh_cfg["paymentMethods"]) == 5
    assert len(fresh_cfg["certificates"]) == 4

    # Reset restores default price, payment methods, and certificates
    status, reset_resp, _ = _call_api(
        "POST",
        "/api/config",
        body={"action": "reset"},
        cookie_header=cookie_header,
    )
    assert status == 200
    assert reset_resp["config"]["services"][0]["price"] == "$25"
    assert len(reset_resp["config"]["paymentMethods"]) == 4
    assert len(reset_resp["config"]["certificates"]) == 3


def test_sanitize_config_preserves_defaults_for_legacy_payload():
    legacy = {
        "services": [{"id": "s1", "title": "Pelo a Pelo", "price": "$28"}],
        "images": {},
    }
    clean = storage.sanitize_config(legacy)
    assert len(clean["paymentMethods"]) == 4
    assert clean["cashPayment"]["title"] == "Efectivo en estudio"
    assert len(clean["certificates"]) == 3


def test_missing_env_credentials_rejects_login(monkeypatch):
    monkeypatch.delenv("ADMIN_USER", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    status, info, _ = _call_api("GET", "/api/auth")
    assert status == 200
    assert info["credentialsConfigured"] is False

    status, err, _ = _call_api(
        "POST",
        "/api/auth",
        body={"action": "login", "username": "anyone", "password": "any"},
    )
    assert status == 503
    assert "ADMIN_USER" in err["error"]


def test_vercel_without_storage_returns_clear_error(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setenv("ADMIN_USER", "test-admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "test-secret-pass-123")
    monkeypatch.setenv("SESSION_SECRET", "test-session-secret-key")
    monkeypatch.delenv("BLOB_READ_WRITE_TOKEN", raising=False)
    monkeypatch.delenv("UPSTASH_REDIS_REST_URL", raising=False)
    monkeypatch.delenv("KV_REST_API_URL", raising=False)

    status, _, resp_headers = _call_api(
        "POST",
        "/api/auth",
        body={"action": "login", "username": "test-admin", "password": "test-secret-pass-123"},
    )
    assert status == 200
    cookie_header = _extract_cookie_header(resp_headers)

    status, auth_info, _ = _call_api("GET", "/api/auth", cookie_header=cookie_header)
    assert auth_info["storage"]["persistent"] is False

    status, err, _ = _call_api(
        "PUT",
        "/api/config",
        body=storage.get_config(),
        cookie_header=cookie_header,
    )
    assert status == 503
    assert "Vercel Blob" in err["error"]
