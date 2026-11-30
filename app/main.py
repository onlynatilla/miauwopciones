"""Punto de entrada de la aplicación Flet de Miauwopciones.

Arquitectura de navegación: ``main.py`` es el único que conoce la sesión y
los callbacks de navegación. Cada vista recibe exactamente las acciones que
necesita (1:1), sin importar a otras vistas ni crear dependencias cruzadas.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Permite ejecutar tanto `python app/main.py` como `python -m app.main`.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import flet as ft

from app import config
from app.controladores import admin_ctrl, adopciones_ctrl, auth_ctrl
from app.controladores.cliente_api import ErrorApi
from app.vistas import (
    admin_panel,
    bienvenida,
    catalogo,
    detalle_gato,
    login,
    mis_solicitudes,
    panel_refugio,
    registrar_gato,
    registro,
)
from app.vistas import componentes


class AplicacionMiauw:
    """Orquesta las pantallas y mantiene la sesión en memoria."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.sesion: dict = {"token": None, "usuario": None}
        self._configurar_pagina()

    # ------------------------------------------------------------------
    # Sesión
    # ------------------------------------------------------------------
    @property
    def token(self) -> str | None:
        return self.sesion.get("token")

    @property
    def usuario(self) -> dict | None:
        return self.sesion.get("usuario")

    def _configurar_pagina(self) -> None:
        self.page.title = config.APP_NOMBRE
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.bgcolor = config.COLOR_FONDO
        self.page.padding = 0
        self.page.window.width = 430
        self.page.window.height = 880
        self.page.window.min_width = 380
        self.page.window.min_height = 640
        self.page.update()

    def _mostrar(self, vista: ft.Control) -> None:
        self.page.controls = [vista]
        self.page.update()

    # ------------------------------------------------------------------
    # Callbacks de navegación (explícitos y 1:1 con las vistas)
    # ------------------------------------------------------------------
    def iniciar(self) -> None:
        self.mostrar_bienvenida()

    def mostrar_bienvenida(self) -> None:
        self._mostrar(
            bienvenida.construir(
                self.page,
                ir_login=self.mostrar_login,
                ir_registro=lambda: self.mostrar_registro(),
                ver_catalogo=self.mostrar_catalogo,
            )
        )

    def mostrar_login(self) -> None:
        self._mostrar(
            login.construir(
                self.page,
                al_entrar=self.iniciar_sesion,
                ir_registro=lambda: self.mostrar_registro(volver=self.mostrar_login),
                volver=self.mostrar_bienvenida,
            )
        )

    def mostrar_registro(self, volver=None) -> None:
        self._mostrar(
            registro.construir(
                self.page,
                al_registrarse=self.iniciar_sesion,
                ir_login=self.mostrar_login,
                volver=volver or self.mostrar_bienvenida,
            )
        )

    def mostrar_catalogo(self) -> None:
        self._mostrar(
            catalogo.construir(
                self.page,
                token=self.token,
                usuario=self.usuario,
                al_abrir_gato=self.mostrar_detalle,
                al_publicar=self.mostrar_registrar_gato,
                cerrar_sesion=self.cerrar_sesion,
                ir_login=self.mostrar_login,
                ir_panel_refugio=self.mostrar_panel_refugio,
                ir_mis_solicitudes=self.mostrar_mis_solicitudes,
                ir_panel_admin=self.mostrar_panel_admin,
            )
        )

    def mostrar_detalle(self, gato: dict) -> None:
        self._mostrar(
            detalle_gato.construir(
                self.page,
                gato=gato,
                token=self.token,
                usuario=self.usuario,
                volver=self.mostrar_catalogo,
                ir_login=self.mostrar_login,
            )
        )

    def mostrar_registrar_gato(self) -> None:
        self._mostrar(
            registrar_gato.construir(
                self.page,
                token=self.token,
                usuario=self.usuario,
                volver=self.mostrar_catalogo,
                al_crear=self.gato_creado,
            )
        )

    def mostrar_panel_refugio(self) -> None:
        if not self.token:
            self.mostrar_login()
            return
        self._mostrar(
            panel_refugio.construir(
                self.page,
                token=self.token,
                listar_recibidas=adopciones_ctrl.listar_recibidas,
                listar_resumen=adopciones_ctrl.resumen_refugio,
                aprobar=adopciones_ctrl.aprobar,
                rechazar=adopciones_ctrl.rechazar,
                volver=self.mostrar_catalogo,
            )
        )

    def mostrar_mis_solicitudes(self) -> None:
        if not self.token:
            self.mostrar_login()
            return
        self._mostrar(
            mis_solicitudes.construir(
                self.page,
                token=self.token,
                listar_mias=adopciones_ctrl.listar_mias,
                volver=self.mostrar_catalogo,
                ver_catalogo=self.mostrar_catalogo,
            )
        )

    def mostrar_panel_admin(self) -> None:
        if not self.token:
            self.mostrar_login()
            return
        self._mostrar(
            admin_panel.construir(
                self.page,
                token=self.token,
                cargar_panel=admin_ctrl.panel,
                cargar_ubicaciones=admin_ctrl.ubicaciones,
                simular=admin_ctrl.simular,
                volver=self.mostrar_catalogo,
            )
        )

    # ------------------------------------------------------------------
    # Callbacks de negocio
    # ------------------------------------------------------------------
    def iniciar_sesion(self, respuesta: dict) -> None:
        self.sesion = {
            "token": respuesta.get("token"),
            "usuario": respuesta.get("usuario"),
        }
        nombre = (self.usuario or {}).get("nombre", "").split(" ")[0]
        componentes.snack(
            self.page,
            f"¡Bienvenido/a, {nombre or 'miaulover'}! 🐾",
            exito=True,
        )
        self.mostrar_catalogo()

    def gato_creado(self, gato: dict) -> None:
        componentes.snack(
            self.page,
            f"¡{gato.get('nombre', 'El gatito')} ya está publicado en adopción!",
            exito=True,
        )
        self.mostrar_catalogo()

    def cerrar_sesion(self) -> None:
        token = self.token
        if token:
            try:
                auth_ctrl.cerrar_sesion(token)
            except ErrorApi:
                # Si la API no responde, igualmente limpiamos la sesión local.
                pass
        self.sesion = {"token": None, "usuario": None}
        componentes.snack(self.page, "Sesión cerrada. ¡Vuelve pronto! 🐾")
        self.mostrar_bienvenida()


def main(page: ft.Page) -> None:
    """Callback principal de Flet."""
    AplicacionMiauw(page).iniciar()


if __name__ == "__main__":
    ft.app(target=main)
