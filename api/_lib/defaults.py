"""Default site configuration for Lili Lashes."""

from copy import deepcopy

DEFAULT_CONFIG = {
    "services": [
        {
            "id": "pelo-a-pelo",
            "title": "Extensiones de Pestañas pelo a pelo",
            "price": "$25",
            "duration": "90 – 120 min",
            "description": (
                "Aplicación clásica de una fibra ultraligera por cada pestaña natural "
                "para un acabado limpio, sutil y elegante."
            ),
        },
        {
            "id": "volumen-uw",
            "title": "Volumen Tecnológico fibras U|W",
            "price": "$25",
            "duration": "120 min",
            "description": (
                "Fibras tecnológicas en forma de U y W que aportan densidad y textura "
                "plumosa sin sobrecargar la pestaña natural."
            ),
        },
        {
            "id": "epilacion-cera",
            "title": "Epilación con cera, corporal y facial",
            "price": "$10 min.",
            "duration": "20 – 45 min",
            "description": (
                "Epilación suave con cera tibia hipoalergénica para rostro y zonas "
                "corporales, cuidando la barrera de tu piel."
            ),
        },
        {
            "id": "laminado-cejas",
            "title": "Laminado de Cejas",
            "price": "$25",
            "duration": "45 – 60 min",
            "description": (
                "Alisado semipermanente que disciplina, peina hacia arriba y aporta "
                "mayor volumen visual a tus cejas naturales."
            ),
        },
        {
            "id": "pigmentacion-cera",
            "title": "Pigmentación con Cera",
            "price": "$25",
            "duration": "45 min",
            "description": (
                "Diseño anatómico de cejas con depilación precisa en cera y "
                "pigmentación suave para enmarcar el rostro."
            ),
        },
        {
            "id": "retoque-retiro",
            "title": "Retoque y Retiro seguro",
            "price": "$5",
            "duration": "30 – 60 min",
            "description": (
                "Mantenimiento de set o retiro profesional con removedor en crema "
                "suave que protege la integridad de tus pestañas."
            ),
        },
    ],
    "images": {
        "hero": {
            "label": "Imagen Principal (Hero)",
            "url": (
                "https://lh3.googleusercontent.com/aida/"
                "ALJJyrCKKc-ZBKM-vXDSuPdt9L5pey-V9EW3_52gEMBXsu4IK7vsNg-HiU66QKyg6L4FInp9nNOQa7au8Hg7senIf4MtGYE6Hepqo-JM053zGANWtAdjmYQ_M7u4kE9izEaLyOhjH5-t-jjwRbpy14mkKpgBrSywHYsH3tUJv0zRuH0FjpCt1B-sy--NT2miTz4GZdSCNR0IaSgX61gvwhs4h4NfDPXK6LRHcSzq5NRxYttRTTi1jQ"
            ),
            "alt": "Extensiones de pestañas impecables y naturales en Lili Lashes",
            "title": "Hero Principal",
            "subtitle": "Foto principal de portada",
        },
        "about": {
            "label": "Foto Sobre Mí",
            "url": (
                "https://lh3.googleusercontent.com/aida/"
                "ALJJyrDQ52SnECoiCtW5RKFeViiuFL0MX8mAegMbTDTgegkzenwENvx8JmP0WPEb_k5PRIkjO1qfQiVVwRxMC1sASgiFHxOaBV_mh4WzlToFjVxU_AU-LUFqKFLp1Y3m8IGUjCpnXJ923Rla5Zm0QeFZnP_atRqoM_wY3jztYEXoUxqR1egigKD_HJW9l7z1JXqh4eLGGAZsGpljT650PLnbcPRi8aHTxCUKjw5yXLLUJNSJ_ElLD_Oz9Q"
            ),
            "alt": "Liliana Stefania Carvajal, lashista certificada de Lili Lashes",
            "title": "Liliana Stefania Carvajal",
            "subtitle": "Retrato profesional",
        },
        "galleryBeforeAfter": {
            "label": "Galería · Antes y Después",
            "url": (
                "https://lh3.googleusercontent.com/aida/"
                "ALJJyrAqaUk3JsvRCNLpcjQcfR5HdBiZmaaDTuDJikldX7OV5ik4DJtu75jd4WVB5OEg4LOgq09Bu1D2xihws_exytIaApX23Amswo3aOn0jJOWSiVSRdiCH6AI9bLXeChh6jzU7POyWfNy0IFjPaI1BZvVI2U4gQgBrQ-j2QMJgjRXWEU4qV2nxEDwoZ8iXiAsvTfTS2t7KLAbGaHnRZMXol-KXLHTWWpaWbDSgIvg8zQzWEDiOR-w5lnn41mVstICc"
            ),
            "alt": "Comparativa Antes y Después de extensiones de pestañas en Lili Lashes",
            "title": "Transformación de mirada",
            "subtitle": "Curvatura y longitud adaptadas a la anatomía del ojo.",
        },
        "galleryWork1": {
            "label": "Galería · Trabajo 1",
            "url": (
                "https://lh3.googleusercontent.com/aida/"
                "ALJJyrAGWqklqUTa_-5Aoq1nl_0ikQrWqRD-DD4UpM6po7NNJjZcHcPOOPE55mOeJDHvV7ShINJIjRb1-3KggyOBoL-XUBq75jFFo1wm9j20AMXqBS5ygaVTDiqKNizLK8717xjwFpkyFCinbPvE26SXkxKfAu8RUu6BEhKEItDSQabXDSvn6COMNbUoHDisOlnj9j35nC3TPCjL8_2yEuo6dK0vM0Dz8354W7W2EWAFXjtHsEMGC8rB9Dzlop0v6w"
            ),
            "alt": "Extensiones Pelo a Pelo acabado natural",
            "title": "Pelo a Pelo",
            "subtitle": "Efecto rímel ligero",
        },
        "galleryWork2": {
            "label": "Galería · Trabajo 2",
            "url": (
                "https://lh3.googleusercontent.com/aida/"
                "ALJJyrA3HGXIFzAoBQ5V4yLOLKsAoKBWD3qD8QUK1DGGgADFJMbEgyOT70K0sm1TcBOgqDEToq-IXC0JIBMSzwaeKHBEhTEGaUxy7CO-_xzUwiEQVRt2AuLGk4tXNqBqqSBPM7-2OfXHsftWX_zeRmLq-cyEJgkKztW7ed8KopLeWVPrIYtyzfu8pCvi9vGJY77rJdS_4F6xaxgHU98G40mw-z1fQOCGehwxUMCUlyCbOowA8wzpitXIs8i-rkyu"
            ),
            "alt": "Volumen Tecnológico fibras U y W",
            "title": "Volumen U|W",
            "subtitle": "Densidad suave y plumosa",
        },
        "galleryWork3": {
            "label": "Galería · Trabajo 3",
            "url": (
                "https://lh3.googleusercontent.com/aida/"
                "ALJJyrCgoni2_o_789uX2aZKzIkcnLORHzzXUQXjvCpkLpy5Qf9-ya6Nd1l9aNyro-GUxJBTrmjZvi9KHemjU4tutGdxtzbtXQ-tFffkWYaI0kOqHC-o3PwNt5lXj2Dnlgyzny6X-zqbnTPg_eGo8rj82R9stKQLVlXb9JOPE7ghcQ2lceTnZlWZvOoNzu4e0Yuo4b5zmtu82xYsd0ELnpxotGgPcxhwEg0vLwv7twh2qnbSPYT18bYIgtE3BNNMKBZI"
            ),
            "alt": "Laminado y Pigmentación de Cejas",
            "title": "Laminado y Pigmentación",
            "subtitle": "Cejas definidas, peinadas y simétricas que armonizan todo tu rostro.",
        },
    },
    "paymentMethods": [
        {
            "id": "pago-movil",
            "name": "Pago Móvil",
            "icon": "smartphone",
            "enabled": True,
            "fields": [
                {"label": "Banco", "value": "Banesco (0134)", "mono": False},
                {"label": "Teléfono", "value": "0422-0144808", "mono": True},
                {"label": "C.I.", "value": "V-27.458.910", "mono": True},
            ],
            "copyValue": "Banesco 0134 | 0422-0144808 | V-27.458.910",
            "copyLabel": "Copiar datos",
        },
        {
            "id": "transferencia",
            "name": "Transferencia bancaria",
            "icon": "account_balance",
            "enabled": True,
            "fields": [
                {"label": "Banco", "value": "Banesco", "mono": False},
                {"label": "Cuenta", "value": "0134-0946-3200-0184-9210", "mono": True},
                {"label": "Titular", "value": "Liliana Carvajal", "mono": False},
            ],
            "copyValue": "0134-0946-3200-0184-9210",
            "copyLabel": "Copiar cuenta",
        },
        {
            "id": "zinli",
            "name": "Zinli",
            "icon": "wallet",
            "enabled": True,
            "fields": [
                {"label": "Correo", "value": "lilashes01@gmail.com", "mono": False},
                {"label": "Titular", "value": "Liliana Carvajal", "mono": False},
            ],
            "copyValue": "lilashes01@gmail.com",
            "copyLabel": "Copiar correo Zinli",
        },
        {
            "id": "binance-pay",
            "name": "Binance Pay",
            "icon": "currency_exchange",
            "enabled": True,
            "fields": [
                {"label": "Pay ID / Correo", "value": "lilashes01@gmail.com", "mono": False},
                {"label": "Moneda", "value": "USDT", "mono": True},
            ],
            "copyValue": "lilashes01@gmail.com",
            "copyLabel": "Copiar Binance Pay",
        },
    ],
    "cashPayment": {
        "enabled": True,
        "title": "Efectivo en estudio",
        "description": (
            "Aceptamos divisas en buen estado directamente en el estudio al finalizar "
            "tu servicio. Recuerda enviar el comprobante si realizas abono previo."
        ),
    },
    "certificates": [
        {
            "id": "cert-pelo-a-pelo",
            "title": "Certificación Profesional Pelo a Pelo",
            "institution": "Formación Lashista Certificada",
            "year": "2023",
            "description": (
                "Aislamiento seguro, mapeo personalizado y salud ocular aplicada a extensiones clásicas."
            ),
            "imageUrl": "",
            "enabled": True,
        },
        {
            "id": "cert-volumen-uw",
            "title": "Especialización en Volumen Tecnológico U|W",
            "institution": "Técnicas Avanzadas de Mirada",
            "year": "2024",
            "description": (
                "Diseño con fibras tecnológicas U y W de bajo peso para máxima retención sin sobrecarga."
            ),
            "imageUrl": "",
            "enabled": True,
        },
        {
            "id": "cert-laminado-cejas",
            "title": "Laminado, Diseño y Pigmentación de Cejas",
            "institution": "Visagismo y Estética Facial",
            "year": "2025",
            "description": (
                "Protocolos de laminado, depilación con cera tibia e higiene profesional."
            ),
            "imageUrl": "",
            "enabled": True,
        },
    ],
}


def get_default_config() -> dict:
    """Return a deep copy of the default site configuration."""
    return deepcopy(DEFAULT_CONFIG)
