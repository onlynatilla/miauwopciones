"""Controlador del catálogo: listar, publicar y adoptar gatitos."""

from __future__ import annotations

from app.controladores.cliente_api import solicitar


def listar_gatos(
    token: str | None = None,
    *,
    estado: str | None = None,
    sexo: str | None = None,
    buscar: str | None = None,
    refugio_id: int | None = None,
) -> list[dict]:
    """Consulta el catálogo con filtros opcionales."""
    parametros: dict[str, object] = {}
    if estado:
        parametros["estado"] = estado
    if sexo:
        parametros["sexo"] = sexo
    if buscar:
        parametros["buscar"] = buscar
    if refugio_id:
        parametros["refugio_id"] = refugio_id

    return solicitar(
        "GET",
        "/gatos",
        token=token,
        parametros=parametros or None,
    )


def obtener_gato(gato_id: int) -> dict:
    return solicitar("GET", f"/gatos/{gato_id}")


def crear_gato(token: str, datos: dict) -> dict:
    """Publica un gatito. El refugio se toma del token en el servidor."""
    return solicitar("POST", "/gatos", token=token, cuerpo=datos)


def adoptar_gato(token: str, gato_id: int, mensaje: str = "") -> dict:
    """Envía la solicitud de adopción y devuelve la adopción creada."""
    return solicitar(
        "POST",
        f"/gatos/{gato_id}/adoptar",
        token=token,
        cuerpo={"mensaje": mensaje},
    )


def mis_adopciones(token: str) -> list[dict]:
    return solicitar("GET", "/adopciones/mias", token=token)
