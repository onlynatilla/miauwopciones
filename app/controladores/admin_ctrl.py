"""Controlador del panel de administración y del IoT simulado."""

from __future__ import annotations

from app.controladores.cliente_api import solicitar


def panel(token: str) -> dict:
    """Resumen, datos del sistema y gatos adoptados con ubicación."""
    return solicitar("GET", "/admin/panel", token=token)


def ubicaciones(token: str, gato_id: int) -> list[dict]:
    """Historial de coordenadas de un gatito."""
    return solicitar("GET", f"/admin/ubicaciones/{gato_id}", token=token)


def reportar(token: str, lectura: dict) -> dict:
    """Envía una lectura real del collar simulado."""
    return solicitar("POST", "/iot/ubicacion", token=token, cuerpo=lectura)


def simular(token: str, gato_id: int | None = None) -> list[dict]:
    """Genera una lectura nueva para demostrar el mapa."""
    parametros = {"gato_id": gato_id} if gato_id is not None else None
    return solicitar("POST", "/iot/simular", token=token, parametros=parametros)
