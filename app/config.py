"""Configuración compartida entre la API (FastAPI) y la app móvil (Flet).

La app Flet consume la API por HTTP, así que la URL base vive en un único
lugar. Para probar en un celular físico, exporta MIAUW_API_URL con la IP
de tu computador, por ejemplo: http://192.168.1.20:8000
"""

import os

# ----------------------------- API ---------------------------------
URL_BASE: str = os.getenv("MIAUW_API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT_SEGUNDOS: float = float(os.getenv("MIAUW_TIMEOUT", "10"))

# --------------------------- Marca ---------------------------------
APP_NOMBRE = "Miauwopciones"
APP_ESLOGAN = "Cada huella merece un hogar"
APP_VERSION = "1.1.0"
FASE = "Semana 3 · Panel admin, mapa e IoT"

# --------------------------- Paleta --------------------------------
COLOR_PRIMARIO = "#7B5EA7"
COLOR_PRIMARIO_OSCURO = "#5E4585"
COLOR_ACENTO = "#F4A261"
COLOR_FONDO = "#FBF7F4"
COLOR_SUPERFICIE = "#FFFFFF"
COLOR_TEXTO = "#2E2A36"
COLOR_TEXTO_SUAVE = "#7A7285"
COLOR_BORDE = "#EAE0F2"
COLOR_EXITO = "#2E9E5B"
COLOR_ADVERTENCIA = "#E08A2E"
COLOR_ERROR = "#D9534F"
COLOR_INFO = "#4A7DBD"
