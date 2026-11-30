"""Pantalla de inicio de sesión."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores import auth_ctrl
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def construir(page: ft.Page, *, al_entrar, ir_registro, volver) -> ft.Container:
    """Formulario de login; ``al_entrar`` recibe ``{token, usuario}``."""
    correo = componentes.campo(
        "Correo electrónico",
        hint="tucorreo@ejemplo.com",
        prefix_icon=ft.Icons.MAIL_OUTLINE,
        keyboard_type=ft.KeyboardType.EMAIL,
        autofocus=True,
    )
    clave = componentes.campo(
        "Contraseña",
        hint="Mínimo 6 caracteres",
        password=True,
        prefix_icon=ft.Icons.LOCK_OUTLINE,
    )
    ingresar = componentes.boton("Ingresar", icono=ft.Icons.LOGIN, alto=50)

    def enviar(e=None):
        correo_txt = (correo.value or "").strip()
        clave_txt = clave.value or ""
        if "@" not in correo_txt or "." not in correo_txt.split("@")[-1]:
            componentes.snack(page, "Escribe un correo electrónico válido.", error=True)
            correo.focus()
            return
        if not clave_txt:
            componentes.snack(page, "Escribe tu contraseña.", error=True)
            clave.focus()
            return

        ingresar.disabled = True
        ingresar.text = "Ingresando..."
        page.update()
        try:
            respuesta = auth_ctrl.login(correo_txt, clave_txt)
        except ErrorApi as error:
            componentes.snack(page, str(error), error=True)
            return
        finally:
            ingresar.disabled = False
            ingresar.text = "Ingresar"
            page.update()

        al_entrar(respuesta)

    ingresar.on_click = enviar
    clave.on_submit = enviar

    return componentes.pantalla(
        ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    icon_color=config.COLOR_TEXTO,
                    tooltip="Volver",
                    on_click=lambda e: volver(),
                ),
                ft.Container(expand=True),
                componentes.logo(38),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        ft.Container(height=10),
        ft.Column(
            controls=[
                ft.Text(
                    "¡Hola de nuevo!",
                    size=28,
                    weight=ft.FontWeight.W_800,
                    color=config.COLOR_TEXTO,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Tu próximo compañero felino te está esperando.",
                    size=13,
                    color=config.COLOR_TEXTO_SUAVE,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=4,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        ft.Container(height=6),
        componentes.tarjeta(
            correo,
            clave,
            ingresar,
            ft.TextButton(
                text="¿No tienes cuenta? Regístrate aquí",
                on_click=lambda e: ir_registro(),
                style=ft.ButtonStyle(color=config.COLOR_PRIMARIO),
            ),
            padding=20,
        ),
        componentes.tarjeta(
            ft.Row(
                controls=[
                    ft.Icon(ft.Icons.INFO_OUTLINE, size=16, color=config.COLOR_INFO),
                    ft.Text("Cuenta de prueba", size=12, weight=ft.FontWeight.W_600, color=config.COLOR_INFO),
                ],
                spacing=6,
                tight=True,
            ),
            ft.Text(
                "Adoptante: adoptante@miauwopciones.com / miauw123\n"
                "Refugio: refugio@miauwopciones.com / miauw123",
                size=11,
                color=config.COLOR_TEXTO_SUAVE,
            ),
            padding=14,
        ),
    )
