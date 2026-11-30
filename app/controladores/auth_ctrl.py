"""Controlador de autenticación: registro, login, logout y usuarios."""

from __future__ import annotations

from app.controladores.cliente_api import solicitar


def registrar(
    nombre: str,
    email: str,
    password: str,
    *,
    telefono: str = "",
    ciudad: str = "",
    rol: str = "adoptante",
) -> dict:
    """Crea la cuenta y devuelve ``{token, tipo, usuario}`` (login automático)."""
    return solicitar(
        "POST",
        "/registro",
        cuerpo={
            "nombre": nombre,
            "email": email,
            "password": password,
            "telefono": telefono,
            "ciudad": ciudad,
            "rol": rol,
        },
    )


def login(email: str, password: str) -> dict:
    """Valida credenciales y devuelve ``{token, tipo, usuario}``."""
    return solicitar(
        "POST",
        "/login",
        cuerpo={"email": email, "password": password},
    )


def cerrar_sesion(token: str) -> None:
    """Invalida el token en el servidor (si falla, la app igual limpia sesión)."""
    solicitar("POST", "/logout", token=token)


def listar_usuarios(token: str, rol: str | None = None) -> list[dict]:
    parametros = {"rol": rol} if rol else None
    return solicitar("GET", "/usuarios", token=token, parametros=parametros)


def mi_perfil(token: str) -> dict:
    return solicitar("GET", "/usuarios/yo", token=token)
