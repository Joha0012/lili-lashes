"""Persistent configuration and image storage for Lili Lashes.

Supports:
1. Upstash Redis / Vercel KV (optional, for config JSON)
2. Vercel Blob (for uploaded images and config JSON in production)
3. Local filesystem (data/site-config.json and public/uploads/) for local dev
"""

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Optional

from _lib.defaults import get_default_config

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
LOCAL_DATA_FILE = ROOT_DIR / "data" / "site-config.json"
LOCAL_UPLOADS_DIR = ROOT_DIR / "public" / "uploads"

BLOB_CONFIG_PREFIX = "config/site-config-"
REDIS_CONFIG_KEY = "lililashes:site_config"

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_IMAGE_BYTES = 4 * 1024 * 1024  # 4 MB


class StorageError(Exception):
    """Base error for storage operations."""


class StorageNotConfiguredError(StorageError):
    """Raised when running on Vercel without Blob or Redis configured."""


def is_vercel_runtime() -> bool:
    """Return True when executing in Vercel serverless environment."""
    return bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))


def _get_redis_env() -> Optional[tuple[str, str]]:
    url = (
        os.environ.get("UPSTASH_REDIS_REST_URL")
        or os.environ.get("KV_REST_API_URL")
        or ""
    ).strip()
    token = (
        os.environ.get("UPSTASH_REDIS_REST_TOKEN")
        or os.environ.get("KV_REST_API_TOKEN")
        or ""
    ).strip()
    if url and token:
        return url.rstrip("/"), token
    return None


def _has_blob_token() -> bool:
    return bool(os.environ.get("BLOB_READ_WRITE_TOKEN", "").strip())


def get_storage_status() -> dict:
    """Return storage diagnostics for the admin dashboard."""
    has_redis = _get_redis_env() is not None
    has_blob = _has_blob_token()
    on_vercel = is_vercel_runtime()

    if has_redis and has_blob:
        return {
            "mode": "upstash+blob",
            "persistent": True,
            "canUploadFiles": True,
            "label": "Vercel Blob + Redis conectados",
        }
    if has_blob:
        return {
            "mode": "vercel-blob",
            "persistent": True,
            "canUploadFiles": True,
            "label": "Vercel Blob conectado",
        }
    if has_redis:
        return {
            "mode": "upstash-only",
            "persistent": True,
            "canUploadFiles": not on_vercel,
            "label": "Redis conectado (para subir archivos conecta Vercel Blob)",
        }
    if on_vercel:
        return {
            "mode": "unconfigured-vercel",
            "persistent": False,
            "canUploadFiles": False,
            "label": "Falta conectar Vercel Blob en Storage",
        }
    return {
        "mode": "local",
        "persistent": True,
        "canUploadFiles": True,
        "label": "Modo local (archivo JSON y carpeta public/uploads)",
    }


def _is_safe_image_url(url: str) -> bool:
    cleaned = (url or "").strip()
    if not cleaned:
        return False
    if cleaned.startswith("/uploads/") or cleaned.startswith("/api/media?"):
        return True
    parsed = urllib.parse.urlparse(cleaned)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _slugify(value: str, fallback: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    return slug[:48] or fallback


ALLOWED_PAYMENT_ICONS = {
    "smartphone",
    "account_balance",
    "wallet",
    "currency_exchange",
    "payments",
    "attach_money",
    "credit_card",
    "qr_code_2",
    "public",
}


def sanitize_config(raw: dict) -> dict:
    """Validate and normalize incoming site config against defaults."""
    defaults = get_default_config()
    if not isinstance(raw, dict):
        return defaults

    # Normalize services
    raw_services = raw.get("services")
    services = []
    if isinstance(raw_services, list):
        for idx, item in enumerate(raw_services[:20]):
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()[:120]
            price = str(item.get("price") or "").strip()[:40]
            duration = str(item.get("duration") or "").strip()[:50]
            description = str(item.get("description") or "").strip()[:400]
            if not title or not price:
                continue
            sid = _slugify(str(item.get("id") or title), f"servicio-{idx + 1}")
            services.append(
                {
                    "id": sid,
                    "title": title,
                    "price": price,
                    "duration": duration or "45 – 60 min",
                    "description": description or "Tratamiento personalizado de Lili Lashes.",
                }
            )
    if not services:
        services = defaults["services"]

    # Normalize images
    raw_images = raw.get("images") if isinstance(raw.get("images"), dict) else {}
    images = {}
    for key, def_img in defaults["images"].items():
        candidate = raw_images.get(key) if isinstance(raw_images.get(key), dict) else {}
        url = str(candidate.get("url") or "").strip()
        if not _is_safe_image_url(url):
            url = def_img["url"]
        images[key] = {
            "label": def_img["label"],
            "url": url,
            "alt": str(candidate.get("alt") or def_img["alt"]).strip()[:180]
            or def_img["alt"],
            "title": str(candidate.get("title") or def_img["title"]).strip()[:100]
            or def_img["title"],
            "subtitle": str(candidate.get("subtitle") or def_img["subtitle"]).strip()[:200]
            or def_img["subtitle"],
        }

    # Normalize payment methods
    raw_methods = raw.get("paymentMethods")
    payment_methods = []
    if isinstance(raw_methods, list):
        for idx, item in enumerate(raw_methods[:12]):
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or "").strip()[:80]
            if not name:
                continue
            icon = str(item.get("icon") or "payments").strip()
            if icon not in ALLOWED_PAYMENT_ICONS:
                icon = "payments"
            enabled = bool(item.get("enabled", True))
            raw_fields = item.get("fields") if isinstance(item.get("fields"), list) else []
            fields = []
            for f in raw_fields[:8]:
                if not isinstance(f, dict):
                    continue
                flabel = str(f.get("label") or "").strip()[:50]
                fvalue = str(f.get("value") or "").strip()[:120]
                if not flabel and not fvalue:
                    continue
                fields.append(
                    {
                        "label": flabel or "Dato",
                        "value": fvalue,
                        "mono": bool(f.get("mono", False)),
                    }
                )
            copy_val = str(item.get("copyValue") or "").strip()[:240]
            if not copy_val and fields:
                copy_val = " | ".join(f["value"] for f in fields if f["value"])
            copy_label = str(item.get("copyLabel") or "").strip()[:40] or "Copiar datos"
            pid = _slugify(str(item.get("id") or name), f"metodo-{idx + 1}")
            payment_methods.append(
                {
                    "id": pid,
                    "name": name,
                    "icon": icon,
                    "enabled": enabled,
                    "fields": fields,
                    "copyValue": copy_val,
                    "copyLabel": copy_label,
                }
            )
    elif raw_methods is None:
        payment_methods = defaults["paymentMethods"]

    raw_cash = raw.get("cashPayment") if isinstance(raw.get("cashPayment"), dict) else {}
    def_cash = defaults["cashPayment"]
    cash_payment = {
        "enabled": bool(raw_cash.get("enabled", def_cash["enabled"])),
        "title": str(raw_cash.get("title") or def_cash["title"]).strip()[:80]
        or def_cash["title"],
        "description": str(raw_cash.get("description") or def_cash["description"]).strip()[:350]
        or def_cash["description"],
    }

    # Normalize certificates
    raw_certs = raw.get("certificates")
    certificates = []
    if isinstance(raw_certs, list):
        for idx, item in enumerate(raw_certs[:20]):
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()[:120]
            if not title:
                continue
            institution = str(item.get("institution") or "").strip()[:100]
            year = str(item.get("year") or "").strip()[:20]
            description = str(item.get("description") or "").strip()[:300]
            image_url = str(item.get("imageUrl") or "").strip()
            if image_url and not _is_safe_image_url(image_url):
                image_url = ""
            cid = _slugify(str(item.get("id") or title), f"certificado-{idx + 1}")
            certificates.append(
                {
                    "id": cid,
                    "title": title,
                    "institution": institution or "Lili Lashes Academy",
                    "year": year,
                    "description": description,
                    "imageUrl": image_url,
                    "enabled": bool(item.get("enabled", True)),
                }
            )
    elif raw_certs is None:
        certificates = defaults["certificates"]

    return {
        "services": services,
        "images": images,
        "paymentMethods": payment_methods,
        "cashPayment": cash_payment,
        "certificates": certificates,
    }


def _redis_get(url: str, token: str, key: str) -> Optional[dict]:
    endpoint = f"{url}/get/{urllib.parse.quote(key, safe='')}"
    req = urllib.request.Request(
        endpoint,
        headers={"Authorization": f"Bearer {token}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        val = payload.get("result")
        if isinstance(val, str) and val:
            return json.loads(val)
        if isinstance(val, dict):
            return val
    except Exception:
        return None
    return None


def _redis_set(url: str, token: str, key: str, data: dict) -> None:
    endpoint = f"{url}/set/{urllib.parse.quote(key, safe='')}"
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status >= 400:
                raise StorageError("Error al guardar en Redis.")
    except urllib.error.URLError as exc:
        raise StorageError(f"No se pudo conectar a Redis: {exc}") from exc


def _blob_put(pathname: str, data: bytes, content_type: str, allow_overwrite: bool = False, cache_max_age: Optional[int] = None):
    from vercel.blob import sync as blob_sync

    kwargs = {
        "access": "public",
        "content_type": content_type,
        "allow_overwrite": allow_overwrite,
    }
    if cache_max_age is not None:
        kwargs["cache_control_max_age"] = cache_max_age

    try:
        uploaded = blob_sync.put_blob(pathname, data, **kwargs)
        return uploaded, "public"
    except Exception as exc:
        msg = str(exc).lower()
        if "private" in msg or "access" in msg:
            kwargs["access"] = "private"
            uploaded = blob_sync.put_blob(pathname, data, **kwargs)
            return uploaded, "private"
        raise


def _blob_get_raw(pathname: str) -> tuple[Optional[bytes], str]:
    from vercel.blob import sync as blob_sync

    for access in ("public", "private"):
        try:
            result = blob_sync.get_blob(pathname, access=access)
            raw = getattr(result, "body", None)
            if raw is None:
                raw = getattr(result, "content", None)
            if raw is None and hasattr(result, "read"):
                raw = result.read()
            meta = getattr(result, "metadata", None)
            ctype = (
                getattr(meta, "content_type", None)
                or getattr(result, "content_type", None)
                or "application/octet-stream"
            )
            if isinstance(raw, (bytes, bytearray)):
                return bytes(raw), ctype
        except Exception as exc:
            msg = str(exc).lower()
            if access == "public" and ("private" in msg or "access" in msg):
                continue
            return None, "application/octet-stream"
    return None, "application/octet-stream"


def _blob_get_config() -> Optional[dict]:
    from vercel.blob import sync as blob_sync

    try:
        entries = list(blob_sync.query_blobs(prefix=BLOB_CONFIG_PREFIX))
    except Exception:
        return None
    if not entries:
        return None

    entries.sort(key=lambda item: getattr(item, "pathname", ""), reverse=True)
    latest_path = getattr(entries[0], "pathname", "")
    if not latest_path:
        return None

    raw, _ = _blob_get_raw(latest_path)
    if not raw:
        return None
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception:
        return None


def get_config() -> dict:
    """Load persisted configuration or fall back to defaults."""
    redis_env = _get_redis_env()
    if redis_env:
        data = _redis_get(redis_env[0], redis_env[1], REDIS_CONFIG_KEY)
        if data:
            return sanitize_config(data)

    if _has_blob_token():
        data = _blob_get_config()
        if data:
            return sanitize_config(data)
        return get_default_config()

    if not is_vercel_runtime() and LOCAL_DATA_FILE.exists():
        try:
            data = json.loads(LOCAL_DATA_FILE.read_text(encoding="utf-8"))
            return sanitize_config(data)
        except Exception:
            return get_default_config()

    return get_default_config()


def save_config(raw_config: dict) -> dict:
    """Validate and persist site configuration."""
    clean = sanitize_config(raw_config)
    redis_env = _get_redis_env()
    saved_somewhere = False

    if redis_env:
        _redis_set(redis_env[0], redis_env[1], REDIS_CONFIG_KEY, clean)
        saved_somewhere = True

    if _has_blob_token():
        from vercel.blob import sync as blob_sync

        try:
            old_entries = [
                item.pathname
                for item in blob_sync.query_blobs(prefix=BLOB_CONFIG_PREFIX)
                if getattr(item, "pathname", None)
            ]
        except Exception:
            old_entries = []

        encoded = json.dumps(clean, ensure_ascii=False, indent=2).encode("utf-8")
        new_path = f"{BLOB_CONFIG_PREFIX}{int(time.time() * 1000)}.json"
        _blob_put(
            new_path,
            encoded,
            content_type="application/json",
            allow_overwrite=True,
            cache_max_age=60,
        )
        if old_entries:
            try:
                blob_sync.delete_blob([p for p in old_entries if p != new_path])
            except Exception:
                pass
        saved_somewhere = True

    if saved_somewhere:
        return clean

    if is_vercel_runtime():
        raise StorageNotConfiguredError(
            "Para guardar cambios en Vercel debes conectar Vercel Blob "
            "(Storage -> Create Database -> Blob) para generar BLOB_READ_WRITE_TOKEN."
        )

    LOCAL_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOCAL_DATA_FILE.write_text(
        json.dumps(clean, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return clean


def upload_image(filename: str, content_bytes: bytes, content_type: str) -> str:
    """Validate and store an uploaded image, returning its accessible URL."""
    ctype = (content_type or "").split(";")[0].strip().lower()
    if ctype not in ALLOWED_IMAGE_TYPES:
        raise StorageError("Formato no soportado. Usa PNG, JPG, WEBP o GIF.")
    if not content_bytes or len(content_bytes) > MAX_IMAGE_BYTES:
        raise StorageError("La imagen debe pesar menos de 4 MB.")

    ext = ALLOWED_IMAGE_TYPES[ctype]
    base_name = Path(filename or "imagen").stem
    safe_stem = _slugify(base_name, "imagen")
    unique_name = f"{uuid.uuid4().hex[:10]}-{safe_stem}{ext}"

    if _has_blob_token():
        pathname = f"images/{unique_name}"
        uploaded, access_mode = _blob_put(pathname, content_bytes, content_type=ctype)
        if access_mode == "public" and getattr(uploaded, "url", None):
            return uploaded.url
        stored_path = getattr(uploaded, "pathname", pathname)
        return f"/api/media?path={urllib.parse.quote(stored_path, safe='')}"

    if is_vercel_runtime():
        raise StorageNotConfiguredError(
            "Para subir imágenes desde tu dispositivo en Vercel conecta Vercel Blob "
            "(Storage -> Blob) para activar BLOB_READ_WRITE_TOKEN, o pega una URL de imagen."
        )

    LOCAL_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    dest = LOCAL_UPLOADS_DIR / unique_name
    dest.write_bytes(content_bytes)
    return f"/uploads/{unique_name}"


def fetch_private_blob(pathname: str) -> tuple[bytes, str]:
    """Fetch a private blob by pathname for /api/media proxy."""
    if not _has_blob_token():
        raise StorageNotConfiguredError("Vercel Blob no configurado.")
    raw, ctype = _blob_get_raw(pathname)
    if raw is None:
        raise StorageError("No se pudo leer el archivo solicitado.")
    return raw, ctype
