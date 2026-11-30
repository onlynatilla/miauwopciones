"""Endpoints de registro, login y consulta de usuarios."""

from __future__ import annotations

import sqlite3
from typing import Callable

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel

from app.bd.conexion import conexion, fila_a_dict, filas_a_dicts
from app.modelos.usuario import (
    RespuestaAuth,
    Rol,
    UsuarioLogin,
    UsuarioPublico,
    UsuarioRegistro,
)
from app.seguridad import crear_token, ahora_iso, hash_password, verificar_password

router = APIRouter(tags=["usuarios"])


# --------------------------------------------------------------------------
# Utilidades de autenticación
# --------------------------------------------------------------------------
def _usuario_publico(fila: sqlite3.Row | dict) -> dict:
    """Quita el hash de la contraseña antes de devolver el usuario."""
    datos = dict(fila)
    datos.pop("password_hash", None)
    return datos


def _token_desde_header(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes iniciar sesión para continuar.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El token de sesión está vacío.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


def usuario_actual(
    authorization: str | None = Header(
        default=None,
        description="Token devuelto por /login o /registro: `Bearer <token>`",
    )
) -> dict:
    """Dependencia FastAPI que resuelve el usuario dueño del token."""
    token = _token_desde_header(authorization)
    with conexion() as conexion_bd:
        fila = conexion_bd.execute(
            """
            SELECT u.*
            FROM sesiones s
            JOIN usuarios u ON u.id = s.usuario_id
            WHERE s.token = ?
            """,
            (token,),
        ).fetchone()
    if fila is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión no es válida o expiró. Inicia sesión nuevamente.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return fila_a_dict(fila)


def requerir_roles(*roles: Rol | str) -> Callable[..., dict]:
    """Fábrica de dependencias para restringir una ruta por rol."""
    permitidos = {rol.value if isinstance(rol, Rol) else str(rol) for rol in roles}

    def dependencia(usuario: dict = Depends(usuario_actual)) -> dict:
        if usuario["rol"] not in permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para realizar esta acción.",
            )
        return usuario

    return dependencia


def _crear_sesion(conexion_bd: sqlite3.Connection, usuario_id: int) -> str:
    token = crear_token()
    conexion_bd.execute(
        "INSERT INTO sesiones (token, usuario_id, creado_en) VALUES (?, ?, ?)",
        (token, usuario_id, ahora_iso()),
    )
    return token


# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------
@router.post(
    "/registro",
    response_model=RespuestaAuth,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un adoptante o un refugio",
)
def registrar(datos: UsuarioRegistro) -> dict:
    with conexion() as conexion_bd:
        existente = conexion_bd.execute(
            "SELECT id FROM usuarios WHERE email = ?", (datos.email,)
        ).fetchone()
        if existente is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe una cuenta registrada con ese correo.",
            )

        cursor = conexion_bd.execute(
            """
            INSERT INTO usuarios (nombre, email, password_hash, telefono, ciudad, rol, creado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datos.nombre,
                datos.email,
                hash_password(datos.password),
                datos.telefono,
                datos.ciudad,
                datos.rol.value,
                ahora_iso(),
            ),
        )
        usuario_id = int(cursor.lastrowid)
        token = _crear_sesion(conexion_bd, usuario_id)
        fila = conexion_bd.execute(
            "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()

    return {
        "token": token,
        "tipo": "bearer",
        "usuario": _usuario_publico(fila),
    }


@router.post(
    "/login",
    response_model=RespuestaAuth,
    summary="Iniciar sesión y obtener un token",
)
def login(datos: UsuarioLogin) -> dict:
    with conexion() as conexion_bd:
        fila = conexion_bd.execute(
            "SELECT * FROM usuarios WHERE email = ?", (datos.email,)
        ).fetchone()
        if fila is None or not verificar_password(datos.password, fila["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Correo o contraseña incorrectos.",
            )
        token = _crear_sesion(conexion_bd, int(fila["id"]))

    return {
        "token": token,
        "tipo": "bearer",
        "usuario": _usuario_publico(fila),
    }


class MensajeRespuesta(BaseModel):
    mensaje: str


@router.post("/logout", response_model=MensajeRespuesta, summary="Cerrar la sesión actual")
def logout(
    authorization: str | None = Header(default=None),
    usuario: dict = Depends(usuario_actual),
) -> dict:
    token = _token_desde_header(authorization)
    with conexion() as conexion_bd:
        conexion_bd.execute("DELETE FROM sesiones WHERE token = ?", (token,))
    return {"mensaje": f"Sesión cerrada. ¡Hasta pronto, {usuario['nombre']}!"}


@router.get(
    "/usuarios",
    response_model=list[UsuarioPublico],
    summary="Listar usuarios registrados",
)
def listar_usuarios(
    usuario: dict = Depends(usuario_actual),
    rol: Rol | None = Query(default=None, description="Filtrar por rol"),
) -> list[dict]:
    del usuario  # solo se usa para exigir autenticación
    consulta = "SELECT * FROM usuarios"
    parametros: tuple = ()
    if rol is not None:
        consulta += " WHERE rol = ?"
        parametros = (rol.value,)
    consulta += " ORDER BY creado_en DESC, id DESC"

    with conexion() as conexion_bd:
        filas = conexion_bd.execute(consulta, parametros).fetchall()
    return [_usuario_publico(fila) for fila in filas]


@router.get(
    "/usuarios/yo",
    response_model=UsuarioPublico,
    summary="Perfil del usuario autenticado",
)
def mi_perfil(usuario: dict = Depends(usuario_actual)) -> dict:
    return _usuario_publico(usuario)
