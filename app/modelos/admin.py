"""Esquemas Pydantic del panel de administración y del IoT simulado."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class DispositivoResumen(BaseModel):
    """Estado actual del collar IoT de un gatito."""

    id: int
    dispositivo_id: str
    estado: str
    bateria: int
    lat: float
    lon: float
    precision_m: int
    actualizado_en: str


class GatoAdoptadoUbicacion(BaseModel):
    """Gatito adoptado con su última ubicación conocida."""

    gato_id: int
    gato_nombre: str
    gato_foto_url: str = ""
    adoptante_nombre: str
    refugio_nombre: str
    aprobado_en: str | None = None
    dispositivo: DispositivoResumen | None = None


class ConteoAdmin(BaseModel):
    """Métricas generales del sistema para el administrador."""

    usuarios: int = 0
    refugios: int = 0
    adoptantes: int = 0
    administradores: int = 0
    gatos: int = 0
    gatos_disponibles: int = 0
    gatos_en_proceso: int = 0
    gatos_adoptados: int = 0
    solicitudes_pendientes: int = 0
    solicitudes_aprobadas: int = 0
    solicitudes_rechazadas: int = 0
    dispositivos_activos: int = 0
    dispositivos_inactivos: int = 0


class UsuarioResumen(BaseModel):
    id: int
    nombre: str
    email: str
    rol: str
    ciudad: str = ""


class RefugioResumen(BaseModel):
    id: int
    nombre: str
    email: str
    ciudad: str = ""
    gatos_publicados: int = 0


class GatoResumen(BaseModel):
    id: int
    nombre: str
    estado: str
    raza: str = ""
    refugio_nombre: str = ""
    tiene_dispositivo: bool = False


class SolicitudResumen(BaseModel):
    id: int
    gato_nombre: str
    adoptante_nombre: str
    estado: str
    creado_en: str


class PanelAdmin(BaseModel):
    """Toda la información que ve el administrador en una sola respuesta."""

    resumen: ConteoAdmin
    usuarios: list[UsuarioResumen] = []
    refugios: list[RefugioResumen] = []
    gatos: list[GatoResumen] = []
    solicitudes: list[SolicitudResumen] = []
    gatos_adoptados: list[GatoAdoptadoUbicacion] = []


class UbicacionRegistro(BaseModel):
    """Punto del historial de un collar."""

    id: int
    lat: float
    lon: float
    precision_m: int
    bateria: int | None = None
    registrado_en: str


class UbicacionReporte(BaseModel):
    """Lectura enviada por un collar IoT simulado."""

    dispositivo_id: str = Field(..., min_length=1, max_length=80)
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)
    bateria: int | None = Field(default=None, ge=0, le=100)
    precision_m: int = Field(default=10, ge=1, le=1000)

    @field_validator("dispositivo_id", mode="before")
    @classmethod
    def limpiar_id(cls, valor: object) -> str:
        return "" if valor is None else str(valor).strip()
