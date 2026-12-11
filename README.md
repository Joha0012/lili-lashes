# Lili Lashes — Sitio Web + Panel Administrador para Vercel

Sitio web de **Lili Lashes** listo para desplegar en **Vercel**, con un panel de administración (`/admin`) protegido por usuario y contraseña para cambiar **precios, servicios, imágenes, certificados y métodos/datos de pago** directamente desde la interfaz.

## Estructura del proyecto

- `public/index.html` — Sitio web público (carga precios, servicios, certificados, métodos de pago e imágenes dinámicamente desde `/api/config`).
- `public/admin.html` — Panel de administración (`/admin`) con login, editor de precios/servicios, subida/cambio de imágenes, gestor de certificados y editor de métodos y datos de pago.
- `api/auth.py` — Inicio/cierre de sesión con cookies firmadas HMAC-SHA256.
- `api/config.py` — Lectura y actualización persistente de precios, servicios, métodos de pago e imágenes.
- `api/upload.py` — Subida de imágenes (guarda en Vercel Blob en producción o en `public/uploads/` en local).
- `api/media.py` — Proxy de imágenes en caso de usar un Blob Store privado.
- `vercel.json` & `requirements.txt` — Configuración lista para Vercel.
- `dev_server.py` — Servidor local para probar todo sin instalar dependencias extra.

---

## 1. Probar en tu computadora (Local)

1. Crea un archivo `.env` (ignorado por Git) copiando `.env.example` y define tu `ADMIN_USER`, `ADMIN_PASSWORD` y `SESSION_SECRET`.
2. Ejecuta el servidor local:

```bash
python dev_server.py
```

Luego abre en tu navegador:
- Sitio web: `http://127.0.0.1:3000`

---

## 2. Subir a Vercel (Paso a paso)

1. **Sube esta carpeta a un repositorio de GitHub** (o usa `vercel` CLI).
2. En [Vercel](https://vercel.com), haz clic en **Add New → Project** e importa tu repositorio (deja Framework Preset en **Other**).
3. **Conecta el almacenamiento persistente (muy importante):**
   - Dentro de tu proyecto en Vercel, ve a la pestaña **Storage → Create Database → Blob**.
   - Conecta el Blob Store al proyecto (esto crea automáticamente la variable `BLOB_READ_WRITE_TOKEN`, necesaria para guardar tus fotos subidas y los cambios de precios).
4. **Configura tu usuario y contraseña de administrador (obligatorio):**
   - Ve a **Settings → Environment Variables** y agrega:
     - `ADMIN_USER` = tu usuario administrador
     - `ADMIN_PASSWORD` = tu contraseña segura
     - `SESSION_SECRET` = cualquier texto largo aleatorio (ej. 32+ caracteres)
5. Haz un **Redeploy** en Vercel para aplicar las variables de entorno.

¡Listo! Entra a la ruta de administración de tu dominio en Vercel para cambiar imágenes, precios, certificados y métodos de pago en tiempo real.
