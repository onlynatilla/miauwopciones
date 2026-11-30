"""Esquemas Pydantic para usuarios, adoptantes y refugios."""

from __future__ import annotations

import re
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

PATRON_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class Rol(str, Enum):
    """Roles disponibles en el MVP."""

    ADOPTANTE = "adoptante"
    REFUGIO = "refugio"
    ADMIN = "admin"


class UsuarioBase(BaseModel):
    """Datos comunes de un adoptante o refugio."""

    nombre: str = Field(..., min_length=2, max_length=60, examples=["Ana Pérez"])
    email: str = Field(..., max_length=120, examples=["ana@correo.com"])
    telefono: str = Field(default="", max_length=30, examples=["+57 300 123 4567"])
    ciudad: str = Field(default="", max_length=60, examples=["Bogotá"])

    @field_validator("nombre", "telefono", "ciudad", mode="before")
    @classmethod
    def limpiar_texto(cls, valor: object) -> str:
        return "" if valor is None else str(valor).strip()

    @field_validator("email", mode="before")
    @classmethod
    def normalizar_email(cls, valor: object) -> str:
        correo = str(valor or "").strip().lower()
        if not PATRON_EMAIL.match(correo):
            raise ValueError("El correo no tiene un formato válido.")
        return correo


class UsuarioRegistro(UsuarioBase):
    """Payload de ``POST /registro``."""

    password: str = Field(..., min_length=6, max_length=72, examples=["miauw123"])
    rol: Rol = Rol.ADOPTANTE

    @field_validator("rol")
    @classmethod
    def validar_rol_publico(cls, valor: Rol) -> Rol:
        if valor is Rol.ADMIN:
            raise ValueError("El rol de administrador solo puede ser asignado por el sistema.")
        return valor


class UsuarioLogin(BaseModel):
    """Payload de ``POST /login``."""

    email: str = Field(..., max_length=120, examples=["adoptante@miauwopciones.com"])
    password: str = Field(..., min_length=1, max_length=72, examples=["miauw123"])

    @field_validator("email", mode="before")
    @classmethod
    def normalizar_email(cls, valor: object) -> str:
        return str(valor or "").strip().lower()


class UsuarioPublico(BaseModel):
    """Datos del usuario que se pueden exponer en la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    email: str
    telefono: str = ""
    ciudad: str = ""
    rol: Rol
    creado_en: str


class RespuestaAuth(BaseModel):
    """Respuesta de registro y login: token + perfil del usuario."""

    token: str
    tipo: str = "bearer"
    usuario: UsuarioPublico
