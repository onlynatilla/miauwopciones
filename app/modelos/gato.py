"""Esquemas Pydantic para gatitos y solicitudes de adopción."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class Sexo(str, Enum):
    MACHO = "macho"
    HEMBRA = "hembra"


class EstadoGato(str, Enum):
    DISPONIBLE = "disponible"
    EN_PROCESO = "en_proceso"
    ADOPTADO = "adoptado"


class EstadoAdopcion(str, Enum):
    PENDIENTE = "pendiente"
    APROBADA = "aprobada"
    RECHAZADA = "rechazada"


class GatoBase(BaseModel):
    """Datos editables de un gatito."""

    nombre: str = Field(..., min_length=1, max_length=60, examples=["Michi"])
    edad_meses: int = Field(default=0, ge=0, le=360, examples=[8])
    sexo: Sexo = Field(..., examples=["macho"])
    raza: str = Field(default="Mestizo", max_length=60, examples=["Criollo"])
    descripcion: str = Field(default="", max_length=1000)
    foto_url: str = Field(default="", max_length=500)
    vacunado: bool = False
    esterilizado: bool = False

    @field_validator("nombre", "raza", "descripcion", "foto_url", mode="before")
    @classmethod
    def limpiar_texto(cls, valor: object) -> str:
        return "" if valor is None else str(valor).strip()


class GatoCrear(GatoBase):
    """Payload de ``POST /gatos`` (solo refugios y administradores)."""


class GatoPublico(GatoBase):
    """Gatito tal como lo devuelve la API."""

    id: int
    refugio_id: int
    refugio_nombre: str
    estado: EstadoGato
    creado_en: str


class SolicitudAdopcion(BaseModel):
    """Payload de ``POST /gatos/{id}/adoptar``."""

    mensaje: str = Field(
        default="",
        max_length=600,
        examples=["Tengo un apartamento seguro y mucha experiencia con gatos."],
    )

    @field_validator("mensaje", mode="before")
    @classmethod
    def limpiar_mensaje(cls, valor: object) -> str:
        return "" if valor is None else str(valor).strip()


class AdopcionPublica(BaseModel):
    """Solicitud de adopción con datos legibles para la interfaz."""

    id: int
    gato_id: int
    gato_nombre: str
    gato_foto_url: str = ""
    gato_estado: EstadoGato | None = None
    adoptante_id: int
    adoptante_nombre: str
    mensaje: str
    estado: EstadoAdopcion
    creado_en: str
    revisado_en: str | None = None
    revisado_por: int | None = None


class ResumenRefugio(BaseModel):
    """Métricas del panel del refugio."""

    gatos_publicados: int = 0
    gatos_disponibles: int = 0
    gatos_en_proceso: int = 0
    gatos_adoptados: int = 0
    solicitudes_pendientes: int = 0
    solicitudes_aprobadas: int = 0
    solicitudes_rechazadas: int = 0
    total_solicitudes: int = 0
