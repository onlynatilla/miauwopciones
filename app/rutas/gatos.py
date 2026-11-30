"""Endpoints del catálogo de gatitos y de solicitudes de adopción."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.bd.conexion import conexion, filas_a_dicts
from app.modelos.gato import (
    AdopcionPublica,
    EstadoAdopcion,
    EstadoGato,
    GatoCrear,
    GatoPublico,
    ResumenRefugio,
    Sexo,
    SolicitudAdopcion,
)
from app.rutas.usuarios import requerir_roles, usuario_actual
from app.seguridad import ahora_iso

router = APIRouter(tags=["gatos"])

CONSULTA_GATO = """
SELECT g.*, u.nombre AS refugio_nombre
FROM gatos g
JOIN usuarios u ON u.id = g.refugio_id
"""

CONSULTA_ADOPCION = """
SELECT a.*,
       g.nombre AS gato_nombre,
       g.foto_url AS gato_foto_url,
       g.estado AS gato_estado,
       g.refugio_id AS gato_refugio_id,
       u.nombre AS adoptante_nombre
FROM adopciones a
JOIN gatos g ON g.id = a.gato_id
JOIN usuarios u ON u.id = a.adoptante_id
"""


def _gato_publico(fila) -> dict:
    """Convierte la fila de SQLite en un gatito serializable."""
    datos = dict(fila)
    datos["vacunado"] = bool(datos.get("vacunado"))
    datos["esterilizado"] = bool(datos.get("esterilizado"))
    return datos


@router.get(
    "/gatos",
    response_model=list[GatoPublico],
    summary="Catálogo de gatitos en adopción",
)
def listar_gatos(
    estado: EstadoGato | None = Query(default=None, description="Filtrar por estado"),
    sexo: Sexo | None = Query(default=None, description="Filtrar por sexo"),
    buscar: str | None = Query(default=None, max_length=60, description="Nombre, raza o descripción"),
    refugio_id: int | None = Query(default=None, ge=1, description="Gatitos de un refugio"),
) -> list[dict]:
    condiciones: list[str] = []
    parametros: list[object] = []

    if estado is not None:
        condiciones.append("g.estado = ?")
        parametros.append(estado.value)
    if sexo is not None:
        condiciones.append("g.sexo = ?")
        parametros.append(sexo.value)
    if refugio_id is not None:
        condiciones.append("g.refugio_id = ?")
        parametros.append(refugio_id)
    if buscar and buscar.strip():
        patron = f"%{buscar.strip()}%"
        condiciones.append("(g.nombre LIKE ? OR g.raza LIKE ? OR g.descripcion LIKE ?)")
        parametros.extend([patron, patron, patron])

    consulta = CONSULTA_GATO
    if condiciones:
        consulta += " WHERE " + " AND ".join(condiciones)
    consulta += " ORDER BY g.creado_en DESC, g.id DESC"

    with conexion() as conexion_bd:
        filas = conexion_bd.execute(consulta, tuple(parametros)).fetchall()

    return [_gato_publico(fila) for fila in filas]


@router.get(
    "/gatos/{gato_id}",
    response_model=GatoPublico,
    summary="Ficha detallada de un gatito",
)
def obtener_gato(gato_id: int) -> dict:
    with conexion() as conexion_bd:
        fila = conexion_bd.execute(
            CONSULTA_GATO + " WHERE g.id = ?", (gato_id,)
        ).fetchone()
    if fila is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El gatito no existe o fue retirado del catálogo.",
        )
    return _gato_publico(fila)


@router.post(
    "/gatos",
    response_model=GatoPublico,
    status_code=status.HTTP_201_CREATED,
    summary="Publicar un gatito en adopción (refugio/admin)",
)
def crear_gato(
    datos: GatoCrear,
    usuario: dict = Depends(requerir_roles("refugio", "admin")),
) -> dict:
    with conexion() as conexion_bd:
        cursor = conexion_bd.execute(
            """
            INSERT INTO gatos (
                nombre, edad_meses, sexo, raza, descripcion, foto_url,
                vacunado, esterilizado, estado, refugio_id, creado_en
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'disponible', ?, ?)
            """,
            (
                datos.nombre,
                datos.edad_meses,
                datos.sexo.value,
                datos.raza or "Mestizo",
                datos.descripcion,
                datos.foto_url,
                int(datos.vacunado),
                int(datos.esterilizado),
                usuario["id"],
                ahora_iso(),
            ),
        )
        gato_id = int(cursor.lastrowid)
        fila = conexion_bd.execute(
            CONSULTA_GATO + " WHERE g.id = ?", (gato_id,)
        ).fetchone()

    return _gato_publico(fila)


@router.post(
    "/gatos/{gato_id}/adoptar",
    response_model=AdopcionPublica,
    status_code=status.HTTP_201_CREATED,
    summary="Enviar una solicitud de adopción",
)
def adoptar_gato(
    gato_id: int,
    solicitud: SolicitudAdopcion,
    usuario: dict = Depends(usuario_actual),
) -> dict:
    if usuario["rol"] != "adoptante":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo las cuentas de adoptante pueden enviar solicitudes de adopción.",
        )

    with conexion() as conexion_bd:
        gato = conexion_bd.execute(
            CONSULTA_GATO + " WHERE g.id = ?", (gato_id,)
        ).fetchone()
        if gato is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El gatito no existe o fue retirado del catálogo.",
            )
        if int(gato["refugio_id"]) == int(usuario["id"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No puedes solicitar la adopción de un gatito de tu propio refugio.",
            )
        if gato["estado"] != EstadoGato.DISPONIBLE.value:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Este gatito ya no está disponible: otra persona inició el proceso de adopción.",
            )

        repetida = conexion_bd.execute(
            """
            SELECT id FROM adopciones
            WHERE gato_id = ? AND adoptante_id = ? AND estado = ?
            """,
            (gato_id, usuario["id"], EstadoAdopcion.PENDIENTE.value),
        ).fetchone()
        if repetida is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya tienes una solicitud pendiente para este gatito.",
            )

        actualizado = conexion_bd.execute(
            "UPDATE gatos SET estado = ? WHERE id = ? AND estado = ?",
            (EstadoGato.EN_PROCESO.value, gato_id, EstadoGato.DISPONIBLE.value),
        )
        if actualizado.rowcount != 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Otra persona acaba de solicitar este gatito. Intenta con otro.",
            )

        cursor = conexion_bd.execute(
            """
            INSERT INTO adopciones (gato_id, adoptante_id, mensaje, estado, creado_en)
            VALUES (?, ?, ?, ?, ?)
            """,
            (gato_id, usuario["id"], solicitud.mensaje, EstadoAdopcion.PENDIENTE.value, ahora_iso()),
        )
        fila = conexion_bd.execute(
            CONSULTA_ADOPCION + " WHERE a.id = ?", (cursor.lastrowid,)
        ).fetchone()

    return dict(fila)


@router.get(
    "/adopciones/mias",
    response_model=list[AdopcionPublica],
    summary="Solicitudes de adopción del adoptante autenticado",
)
def mis_adopciones(usuario: dict = Depends(usuario_actual)) -> list[dict]:
    with conexion() as conexion_bd:
        filas = conexion_bd.execute(
            CONSULTA_ADOPCION
            + " WHERE a.adoptante_id = ? ORDER BY a.creado_en DESC, a.id DESC",
            (usuario["id"],),
        ).fetchall()
    return filas_a_dicts(filas)


@router.get(
    "/adopciones/recibidas",
    response_model=list[AdopcionPublica],
    tags=["adopciones"],
    summary="Solicitudes recibidas por los gatitos del refugio",
)
def adopciones_recibidas(
    usuario: dict = Depends(requerir_roles("refugio", "admin")),
    estado: EstadoAdopcion | None = Query(default=None, description="Filtrar por estado"),
) -> list[dict]:
    """Lista las solicitudes de los gatitos publicados por el refugio."""
    consulta = CONSULTA_ADOPCION + " WHERE g.refugio_id = ?"
    parametros: list[object] = [usuario["id"]]
    if estado is not None:
        consulta += " AND a.estado = ?"
        parametros.append(estado.value)
    # Las pendientes primero, luego las más recientes.
    consulta += " ORDER BY (a.estado = 'pendiente') DESC, a.creado_en DESC, a.id DESC"

    with conexion() as conexion_bd:
        filas = conexion_bd.execute(consulta, tuple(parametros)).fetchall()
    return filas_a_dicts(filas)


def _decidir_adopcion(adopcion_id: int, usuario: dict, nueva_estado: EstadoAdopcion) -> dict:
    """Aprueba o rechaza una solicitud y sincroniza el estado del gatito."""
    ahora = ahora_iso()
    with conexion() as conexion_bd:
        solicitud = conexion_bd.execute(
            CONSULTA_ADOPCION + " WHERE a.id = ?", (adopcion_id,)
        ).fetchone()
        if solicitud is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La solicitud de adopción no existe.",
            )
        if int(solicitud["gato_refugio_id"]) != int(usuario["id"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Esta solicitud pertenece a otro refugio.",
            )
        if solicitud["estado"] != EstadoAdopcion.PENDIENTE.value:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Esta solicitud ya fue revisada anteriormente.",
            )

        gato_id = int(solicitud["gato_id"])
        if nueva_estado is EstadoAdopcion.APROBADA:
            if solicitud["gato_estado"] != EstadoGato.EN_PROCESO.value:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="El gatito ya no está en proceso; no se puede aprobar.",
                )

            revision = conexion_bd.execute(
                """
                UPDATE adopciones
                SET estado = ?, revisado_en = ?, revisado_por = ?
                WHERE id = ? AND estado = ?
                """,
                (nueva_estado.value, ahora, usuario["id"], adopcion_id, EstadoAdopcion.PENDIENTE.value),
            )
            if revision.rowcount != 1:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="La solicitud cambió de estado mientras se revisaba.",
                )

            conexion_bd.execute(
                "UPDATE gatos SET estado = ? WHERE id = ? AND estado = ?",
                (EstadoGato.ADOPTADO.value, gato_id, EstadoGato.EN_PROCESO.value),
            )
            # Por si existieran solicitudes pendientes heredadas de la Semana 1.
            conexion_bd.execute(
                """
                UPDATE adopciones
                SET estado = ?, revisado_en = ?, revisado_por = ?
                WHERE gato_id = ? AND estado = ? AND id <> ?
                """,
                (
                    EstadoAdopcion.RECHAZADA.value,
                    ahora,
                    usuario["id"],
                    gato_id,
                    EstadoAdopcion.PENDIENTE.value,
                    adopcion_id,
                ),
            )
        else:
            revision = conexion_bd.execute(
                """
                UPDATE adopciones
                SET estado = ?, revisado_en = ?, revisado_por = ?
                WHERE id = ? AND estado = ?
                """,
                (nueva_estado.value, ahora, usuario["id"], adopcion_id, EstadoAdopcion.PENDIENTE.value),
            )
            if revision.rowcount != 1:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="La solicitud cambió de estado mientras se revisaba.",
                )

            pendientes = conexion_bd.execute(
                "SELECT COUNT(*) AS total FROM adopciones WHERE gato_id = ? AND estado = ?",
                (gato_id, EstadoAdopcion.PENDIENTE.value),
            ).fetchone()["total"]
            if pendientes == 0:
                # Al rechazar la única solicitud, el gatito vuelve al catálogo.
                conexion_bd.execute(
                    "UPDATE gatos SET estado = ? WHERE id = ? AND estado = ?",
                    (EstadoGato.DISPONIBLE.value, gato_id, EstadoGato.EN_PROCESO.value),
                )

        actualizada = conexion_bd.execute(
            CONSULTA_ADOPCION + " WHERE a.id = ?", (adopcion_id,)
        ).fetchone()

    return dict(actualizada)


@router.patch(
    "/adopciones/{adopcion_id}/aprobar",
    response_model=AdopcionPublica,
    tags=["adopciones"],
    summary="Aprobar una solicitud de adopción",
)
def aprobar_adopcion(
    adopcion_id: int,
    usuario: dict = Depends(requerir_roles("refugio", "admin")),
) -> dict:
    """Aprueba la solicitud y marca el gatito como adoptado."""
    return _decidir_adopcion(adopcion_id, usuario, EstadoAdopcion.APROBADA)


@router.patch(
    "/adopciones/{adopcion_id}/rechazar",
    response_model=AdopcionPublica,
    tags=["adopciones"],
    summary="Rechazar una solicitud de adopción",
)
def rechazar_adopcion(
    adopcion_id: int,
    usuario: dict = Depends(requerir_roles("refugio", "admin")),
) -> dict:
    """Rechaza la solicitud y devuelve el gatito al catálogo si no hay más solicitudes."""
    return _decidir_adopcion(adopcion_id, usuario, EstadoAdopcion.RECHAZADA)


@router.get(
    "/refugio/resumen",
    response_model=ResumenRefugio,
    tags=["refugio"],
    summary="Métricas del panel del refugio",
)
def resumen_refugio(
    usuario: dict = Depends(requerir_roles("refugio", "admin")),
) -> dict:
    """Cuenta gatitos y solicitudes del refugio autenticado."""
    with conexion() as conexion_bd:
        gatos = conexion_bd.execute(
            """
            SELECT estado, COUNT(*) AS total
            FROM gatos WHERE refugio_id = ? GROUP BY estado
            """,
            (usuario["id"],),
        ).fetchall()
        solicitudes = conexion_bd.execute(
            """
            SELECT a.estado, COUNT(*) AS total
            FROM adopciones a
            JOIN gatos g ON g.id = a.gato_id
            WHERE g.refugio_id = ?
            GROUP BY a.estado
            """,
            (usuario["id"],),
        ).fetchall()

    por_gato = {fila["estado"]: fila["total"] for fila in gatos}
    por_solicitud = {fila["estado"]: fila["total"] for fila in solicitudes}
    return {
        "gatos_publicados": sum(por_gato.values()),
        "gatos_disponibles": por_gato.get(EstadoGato.DISPONIBLE.value, 0),
        "gatos_en_proceso": por_gato.get(EstadoGato.EN_PROCESO.value, 0),
        "gatos_adoptados": por_gato.get(EstadoGato.ADOPTADO.value, 0),
        "solicitudes_pendientes": por_solicitud.get(EstadoAdopcion.PENDIENTE.value, 0),
        "solicitudes_aprobadas": por_solicitud.get(EstadoAdopcion.APROBADA.value, 0),
        "solicitudes_rechazadas": por_solicitud.get(EstadoAdopcion.RECHAZADA.value, 0),
        "total_solicitudes": sum(por_solicitud.values()),
    }
