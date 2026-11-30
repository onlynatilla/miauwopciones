"""API REST de Miauwopciones.

Ejecutar desde la raíz del proyecto:
    uvicorn app.servidor_api:app --reload --port 8000
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.bd.conexion import RUTA_BD, inicializar_bd
from app.rutas import admin, gatos, usuarios


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Crea la base de datos y las tablas al arrancar la API."""
    inicializar_bd()
    yield


app = FastAPI(
    title=f"{config.APP_NOMBRE} API",
    description=(
        "API para la adopción responsable de gatitos. "
        "Incluye panel de administración, mapa de ubicación y collares IoT simulados."
    ),
    version=config.APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(usuarios.router)
app.include_router(gatos.router)
app.include_router(admin.router)


@app.get("/", tags=["salud"], summary="Información de la API")
def raiz() -> dict:
    return {
        "aplicacion": config.APP_NOMBRE,
        "version": config.APP_VERSION,
        "fase": config.FASE,
        "mensaje": "¡Miau! La API está funcionando.",
        "docs": "/docs",
        "base_datos": str(RUTA_BD),
    }


@app.get("/health", tags=["salud"], summary="Estado del servicio")
def health() -> dict:
    return {"estado": "ok"}
