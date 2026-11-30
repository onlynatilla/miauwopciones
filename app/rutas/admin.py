"""Panel de administración y endpoints del IoT simulado (collares GPS)."""

from __future__ import annotations

import random

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.bd.conexion import conexion, filas_a_dicts
from app.modelos.admin import (
    ConteoAdmin,
    DispositivoResumen,
    PanelAdmin,
    UbicacionRegistro,
    UbicacionReporte,
)
from app.rutas.usuarios import requerir_roles, usuario_actual
from app.seguridad import ahora_iso

router = APIRouter(tags=["admin", "iot"])

CONSULTA_DISPOSITIVO = """
SELECT d.*,
       g.nombre AS gato_nombre,
       g.foto_url AS gato_foto_url,
       g.refugio_id AS gato_refugio_id,
       u.nombre AS refugio_nombre,
       au.nombre AS adoptante_nombre,
       a.revisado_en AS aprobado_en,
       a.adoptante_id AS adoptante_id
FROM dispositivos_iot d
JOIN gatos g ON g.id = d.gato_id
JOIN usuarios u ON u.id = g.refugio_id
LEFT JOIN adopciones a ON a.gato_id = g.id AND a.estado = 'aprobada'
LEFT JOIN usuarios au ON au.id = a.adoptante_id
"""


def _conteos(conexion_bd) -> ConteoAdmin:
    """Construye las métricas globales del sistema."""
    usuarios = {
        fila["rol"]: fila["total"]
        for fila in conexion_bd.execute(
            "SELECT rol, COUNT(*) AS total FROM usuarios GROUP BY rol"
        ).fetchall()
    }
    gatos = {
        fila["estado"]: fila["total"]
        for fila in conexion_bd.execute(
            "SELECT estado, COUNT(*) AS total FROM gatos GROUP BY estado"
        ).fetchall()
    }
    solicitudes = {
        fila["estado"]: fila["total"]
        for fila in conexion_bd.execute(
            "SELECT estado, COUNT(*) AS total FROM adopciones GROUP BY estado"
        ).fetchall()
    }
    dispositivos = {
        fila["estado"]: fila["total"]
        for fila in conexion_bd.execute(
            "SELECT estado, COUNT(*) AS total FROM dispositivos_iot GROUP BY estado"
        ).fetchall()
    }
    return ConteoAdmin(
        usuarios=sum(usuarios.values()),
        refugios=usuarios.get("refugio", 0),
        adoptantes=usuarios.get("adoptante", 0),
        administradores=usuarios.get("admin", 0),
        gatos=sum(gatos.values()),
        gatos_disponibles=gatos.get("disponible", 0),
        gatos_en_proceso=gatos.get("en_proceso", 0),
        gatos_adoptados=gatos.get("adoptado", 0),
        solicitudes_pendientes=solicitudes.get("pendiente", 0),
        solicitudes_aprobadas=solicitudes.get("aprobada", 0),
        solicitudes_rechazadas=solicitudes.get("rechazada", 0),
        dispositivos_activos=dispositivos.get("activo", 0),
        dispositivos_inactivos=sum(v for k, v in dispositivos.items() if k != "activo"),
    )


@router.get(
    "/admin/panel",
    response_model=PanelAdmin,
    summary="Panel completo del administrador",
)
def panel_admin(
    _: dict = Depends(requerir_roles("admin")),
) -> dict:
    """Devuelve resumen, usuarios, refugios, gatos, solicitudes e IoT."""
    with conexion() as conexion_bd:
        resumen = _conteos(conexion_bd)
        usuarios = filas_a_dicts(
            conexion_bd.execute(
                "SELECT id, nombre, email, rol, ciudad FROM usuarios ORDER BY id"
            ).fetchall()
        )
        refugios = filas_a_dicts(
            conexion_bd.execute(
                """
                SELECT u.id, u.nombre, u.email, u.ciudad, COUNT(g.id) AS gatos_publicados
                FROM usuarios u
                LEFT JOIN gatos g ON g.refugio_id = u.id
                WHERE u.rol IN ('refugio', 'admin')
                GROUP BY u.id
                ORDER BY u.id
                """
            ).fetchall()
        )
        gatos = filas_a_dicts(
            conexion_bd.execute(
                """
                SELECT g.id, g.nombre, g.estado, g.raza, u.nombre AS refugio_nombre,
                       CASE WHEN d.id IS NULL THEN 0 ELSE 1 END AS tiene_dispositivo
                FROM gatos g
                JOIN usuarios u ON u.id = g.refugio_id
                LEFT JOIN dispositivos_iot d ON d.gato_id = g.id
                ORDER BY g.id DESC
                """
            ).fetchall()
        )
        solicitudes = filas_a_dicts(
            conexion_bd.execute(
                """
                SELECT a.id, g.nombre AS gato_nombre, u.nombre AS adoptante_nombre,
                       a.estado, a.creado_en
                FROM adopciones a
                JOIN gatos g ON g.id = a.gato_id
                JOIN usuarios u ON u.id = a.adoptante_id
                ORDER BY a.id DESC
                """
            ).fetchall()
        )
        filas_adoptados = conexion_bd.execute(
            CONSULTA_DISPOSITIVO
            + " WHERE g.estado = 'adoptado' AND a.id IS NOT NULL"
            + " ORDER BY d.actualizado_en DESC"
        ).fetchall()
        adoptados: list[dict] = []
        for fila in filas_adoptados:
            dato = dict(fila)
            dato["dispositivo"] = {
                clave: dato[clave]
                for clave in (
                    "id",
                    "dispositivo_id",
                    "estado",
                    "bateria",
                    "lat",
                    "lon",
                    "precision_m",
                    "actualizado_en",
                )
            }
            adoptados.append(dato)

    return {
        "resumen": resumen,
        "usuarios": usuarios,
        "refugios": refugios,
        "gatos": gatos,
        "solicitudes": solicitudes,
        "gatos_adoptados": adoptados,
    }


@router.get(
    "/admin/ubicaciones/{gato_id}",
    response_model=list[UbicacionRegistro],
    summary="Historial de ubicaciones de un gatito",
)
def historial_ubicaciones(
    gato_id: int,
    _: dict = Depends(requerir_roles("admin")),
) -> list[dict]:
    """Devuelve las últimas 100 lecturas del collar de un gato."""
    with conexion() as conexion_bd:
        dispositivo = conexion_bd.execute(
            "SELECT id FROM dispositivos_iot WHERE gato_id = ?", (gato_id,)
        ).fetchone()
        if dispositivo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ese gatito no tiene un dispositivo IoT registrado.",
            )
        filas = conexion_bd.execute(
            """
            SELECT id, lat, lon, precision_m, bateria, registrado_en
            FROM ubicaciones_iot
            WHERE dispositivo_id = ?
            ORDER BY registrado_en DESC, id DESC
            LIMIT 100
            """,
            (dispositivo["id"],),
        ).fetchall()
    return filas_a_dicts(filas)


@router.post(
    "/iot/ubicacion",
    response_model=DispositivoResumen,
    summary="Reportar una lectura del collar IoT",
)
def reportar_ubicacion(
    lectura: UbicacionReporte,
    usuario: dict = Depends(usuario_actual),
) -> dict:
    """Guarda una coordenada enviada por un collar simulado.

    Administradores y refugios pueden reportar cualquier collar de su carga;
    un adoptante solo puede reportar el collar del gato que adoptó.
    """
    with conexion() as conexion_bd:
        dispositivo = conexion_bd.execute(
            CONSULTA_DISPOSITIVO + " WHERE d.dispositivo_id = ?",
            (lectura.dispositivo_id,),
        ).fetchone()
        if dispositivo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No existe un collar con ese identificador.",
            )
        if usuario["rol"] == "refugio" and int(dispositivo["gato_refugio_id"]) != int(usuario["id"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Ese collar pertenece a otro refugio.",
            )
        if usuario["rol"] == "adoptante" and int(dispositivo["adoptante_id"] or 0) != int(usuario["id"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Solo puedes reportar la ubicación de tu propio gatito adoptado.",
            )

        ahora = ahora_iso()
        bateria = lectura.bateria if lectura.bateria is not None else dispositivo["bateria"]
        conexion_bd.execute(
            """
            UPDATE dispositivos_iot
            SET lat = ?, lon = ?, precision_m = ?, bateria = ?, actualizado_en = ?
            WHERE id = ?
            """,
            (
                lectura.lat,
                lectura.lon,
                lectura.precision_m,
                bateria,
                ahora,
                dispositivo["id"],
            ),
        )
        conexion_bd.execute(
            """
            INSERT INTO ubicaciones_iot (
                dispositivo_id, lat, lon, precision_m, bateria, registrado_en
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                dispositivo["id"],
                lectura.lat,
                lectura.lon,
                lectura.precision_m,
                bateria,
                ahora,
            ),
        )
        actualizado = conexion_bd.execute(
            "SELECT * FROM dispositivos_iot WHERE id = ?", (dispositivo["id"],)
        ).fetchone()
    return dict(actualizado)


@router.post(
    "/iot/simular",
    response_model=list[DispositivoResumen],
    summary="Simular una nueva lectura de los collares",
)
def simular_lectura(
    gato_id: int | None = Query(default=None, description="Gato específico; si se omite, todos"),
    _: dict = Depends(requerir_roles("admin")),
) -> list[dict]:
    """Mueve un poco las coordenadas para demostrar el IoT en el mapa."""
    with conexion() as conexion_bd:
        consulta = "SELECT * FROM dispositivos_iot WHERE estado = 'activo'"
        parametros: tuple = ()
        if gato_id is not None:
            consulta += " AND gato_id = ?"
            parametros = (gato_id,)
        dispositivos = conexion_bd.execute(consulta, parametros).fetchall()
        if not dispositivos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No hay collares activos para simular.",
            )

        ahora = ahora_iso()
        respuesta: list[dict] = []
        for dispositivo in dispositivos:
            lat = max(-89.9, min(89.9, dispositivo["lat"] + random.uniform(-0.006, 0.006)))
            lon = max(-179.9, min(179.9, dispositivo["lon"] + random.uniform(-0.006, 0.006)))
            bateria = max(1, dispositivo["bateria"] - random.randint(0, 2))
            conexion_bd.execute(
                """
                UPDATE dispositivos_iot
                SET lat = ?, lon = ?, bateria = ?, actualizado_en = ?
                WHERE id = ?
                """,
                (lat, lon, bateria, ahora, dispositivo["id"]),
            )
            conexion_bd.execute(
                """
                INSERT INTO ubicaciones_iot (
                    dispositivo_id, lat, lon, precision_m, bateria, registrado_en
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    dispositivo["id"],
                    lat,
                    lon,
                    dispositivo["precision_m"],
                    bateria,
                    ahora,
                ),
            )
            actualizado = conexion_bd.execute(
                "SELECT * FROM dispositivos_iot WHERE id = ?", (dispositivo["id"],)
            ).fetchone()
            respuesta.append(dict(actualizado))
    return respuesta
