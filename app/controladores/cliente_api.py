"""Cliente HTTP compartido por los controladores de la app Flet.

Las vistas nunca llaman a ``httpx`` directamente: usan los controladores,
que traducen los errores de red o de la API a ``ErrorApi`` con un mensaje
listo para mostrar en pantalla.
"""

from __future__ import annotations

from typing import Any

import httpx

from app import config


class ErrorApi(Exception):
    """Error de comunicación con la API con mensaje apto para el usuario."""


def _mensaje_error(respuesta: httpx.Response) -> str:
    try:
        detalle = respuesta.json().get("detail")
    except (ValueError, AttributeError):
        detalle = None

    if isinstance(detalle, list):
        # Errores de validación de Pydantic / FastAPI
        partes: list[str] = []
        for item in detalle:
            if not isinstance(item, dict):
                continue
            campos = ".".join(
                str(parte) for parte in item.get("loc", []) if parte not in ("body", "query", "path")
            )
            mensaje = str(item.get("msg", "Dato inválido"))
            partes.append(f"{campos}: {mensaje}" if campos else mensaje)
        return " | ".join(partes) or "Los datos enviados no son válidos."

    if detalle:
        return str(detalle)
    if respuesta.status_code == 401:
        return "Tu sesión expiró. Inicia sesión nuevamente."
    return f"La API respondió con un error {respuesta.status_code}."


def solicitar(
    metodo: str,
    ruta: str,
    *,
    token: str | None = None,
    cuerpo: dict | None = None,
    parametros: dict | None = None,
) -> Any:
    """Ejecuta una petición HTTP y devuelve el JSON (o ``None`` si está vacío)."""
    url = f"{config.URL_BASE}{ruta}"
    cabeceras = {"Accept": "application/json"}
    if token:
        cabeceras["Authorization"] = f"Bearer {token}"

    try:
        with httpx.Client(timeout=config.TIMEOUT_SEGUNDOS) as cliente:
            respuesta = cliente.request(
                metodo,
                url,
                headers=cabeceras,
                json=cuerpo,
                params=parametros,
            )
    except httpx.RequestError as error:
        raise ErrorApi(
            f"No se pudo conectar con la API en {config.URL_BASE}. "
            "Verifica que el servidor esté en ejecución."
        ) from error

    if respuesta.status_code >= 400:
        raise ErrorApi(_mensaje_error(respuesta))

    if not respuesta.content or respuesta.status_code == 204:
        return None
    try:
        return respuesta.json()
    except ValueError:
        return respuesta.text
