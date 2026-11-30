"""Utilidades de seguridad: hash de contraseñas, tokens y fechas.

Las contraseñas nunca se guardan en texto plano: se almacenan con PBKDF2
(SHA-256 + sal aleatoria). Los tokens de sesión son opacos y se guardan en
la tabla ``sesiones`` para poder invalidarlos al cerrar sesión.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timezone

ITERACIONES_PBKDF2 = 120_000
ALGORITMO = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    """Devuelve ``algoritmo$iteraciones$sal$hash`` listo para SQLite."""
    sal = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(sal), ITERACIONES_PBKDF2
    ).hex()
    return f"{ALGORITMO}${ITERACIONES_PBKDF2}${sal}${digest}"


def verificar_password(password: str, almacenado: str) -> bool:
    """Compara una contraseña en claro con el hash almacenado."""
    try:
        algoritmo, iteraciones, sal, digest = almacenado.split("$", 3)
        if algoritmo != ALGORITMO:
            return False
        calculado = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(sal), int(iteraciones)
        ).hex()
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(calculado, digest)


def crear_token() -> str:
    """Token opaco de sesión (no contiene información del usuario)."""
    return secrets.token_urlsafe(32)


def ahora_iso() -> str:
    """Fecha UTC en ISO-8601, ordenable como texto en SQLite."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def formatear_fecha(iso: str, por_defecto: str = "—") -> str:
    """Convierte una fecha ISO de la API a ``dd/mm/aaaa`` para la interfaz."""
    if not iso:
        return por_defecto
    try:
        fecha = datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except ValueError:
        return str(iso)[:10] or por_defecto
    return fecha.strftime("%d/%m/%Y")
