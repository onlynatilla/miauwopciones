"""Controlador del flujo de adopciones para refugios y adoptantes.

Centraliza las peticiones de adopción para que las vistas del panel del
refugio y de "Mis solicitudes" no conozcan rutas ni detalles de HTTP.
"""

from __future__ import annotations

from app.controladores.cliente_api import solicitar


def listar_recibidas(token: str, estado: str | None = None) -> list[dict]:
    """Solicitudes de los gatitos del refugio autenticado."""
    parametros = {"estado": estado} if estado else None
    return solicitar(
        "GET",
        "/adopciones/recibidas",
        token=token,
        parametros=parametros,
    )


def listar_mias(token: str) -> list[dict]:
    """Solicitudes enviadas por el adoptante autenticado."""
    return solicitar("GET", "/adopciones/mias", token=token)


def aprobar(token: str, adopcion_id: int) -> dict:
    """Aprueba una solicitud; el gatito pasa a 'adoptado'."""
    return solicitar("PATCH", f"/adopciones/{adopcion_id}/aprobar", token=token)


def rechazar(token: str, adopcion_id: int) -> dict:
    """Rechaza una solicitud; el gatito vuelve a 'disponible' si queda libre."""
    return solicitar("PATCH", f"/adopciones/{adopcion_id}/rechazar", token=token)


def resumen_refugio(token: str) -> dict:
    """Métricas para las tarjetas del panel del refugio."""
    return solicitar("GET", "/refugio/resumen", token=token)
