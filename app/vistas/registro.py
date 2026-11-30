"""Formulario de registro para adoptantes y refugios."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores import auth_ctrl
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def _dropdown_rol() -> ft.Dropdown:
    return ft.Dropdown(
        label="Tipo de cuenta",
        value="adoptante",
        options=[
            ft.dropdown.Option(key="adoptante", text="Adoptante: quiero adoptar"),
            ft.dropdown.Option(key="refugio", text="Refugio: quiero publicar gatitos"),
        ],
        text_size=14,
        border_radius=14,
        filled=True,
        fill_color=config.COLOR_SUPERFICIE,
        border_color=config.COLOR_BORDE,
        focused_border_color=config.COLOR_PRIMARIO,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=8),
    )


def construir(page: ft.Page, *, al_registrarse, ir_login, volver) -> ft.Container:
    """Formulario de creación de cuenta con login automático al finalizar."""
    nombre = componentes.campo(
        "Nombre completo",
        hint="Ana Pérez",
        prefix_icon=ft.Icons.PERSON_OUTLINE,
        autofocus=True,
    )
    correo = componentes.campo(
        "Correo electrónico",
        hint="ana@correo.com",
        prefix_icon=ft.Icons.MAIL_OUTLINE,
        keyboard_type=ft.KeyboardType.EMAIL,
    )
    telefono = componentes.campo(
        "Teléfono (opcional)",
        hint="+57 300 123 4567",
        prefix_icon=ft.Icons.PHONE,
        keyboard_type=ft.KeyboardType.PHONE,
    )
    ciudad = componentes.campo(
        "Ciudad (opcional)",
        hint="Bogotá",
        prefix_icon=ft.Icons.LOCATION_ON,
    )
    rol = _dropdown_rol()
    clave = componentes.campo(
        "Contraseña",
        hint="Mínimo 6 caracteres",
        password=True,
        prefix_icon=ft.Icons.LOCK_OUTLINE,
    )
    confirmar = componentes.campo(
        "Confirmar contraseña",
        hint="Repite tu contraseña",
        password=True,
        prefix_icon=ft.Icons.LOCK_OUTLINE,
    )
    crear = componentes.boton("Crear mi cuenta", icono=ft.Icons.PETS, alto=50)

    def enviar(e=None):
        nombre_txt = (nombre.value or "").strip()
        correo_txt = (correo.value or "").strip()
        clave_txt = clave.value or ""
        confirmar_txt = confirmar.value or ""

        if len(nombre_txt) < 2:
            componentes.snack(page, "Escribe tu nombre (mínimo 2 caracteres).", error=True)
            nombre.focus()
            return
        if "@" not in correo_txt or "." not in correo_txt.split("@")[-1]:
            componentes.snack(page, "Escribe un correo electrónico válido.", error=True)
            correo.focus()
            return
        if len(clave_txt) < 6:
            componentes.snack(page, "La contraseña debe tener al menos 6 caracteres.", error=True)
            clave.focus()
            return
        if clave_txt != confirmar_txt:
            componentes.snack(page, "Las contraseñas no coinciden.", error=True)
            confirmar.focus()
            return

        crear.disabled = True
        crear.text = "Creando cuenta..."
        page.update()
        try:
            respuesta = auth_ctrl.registrar(
                nombre_txt,
                correo_txt,
                clave_txt,
                telefono=(telefono.value or "").strip(),
                ciudad=(ciudad.value or "").strip(),
                rol=rol.value or "adoptante",
            )
        except ErrorApi as error:
            componentes.snack(page, str(error), error=True)
            return
        finally:
            crear.disabled = False
            crear.text = "Crear mi cuenta"
            page.update()

        al_registrarse(respuesta)

    crear.on_click = enviar
    confirmar.on_submit = enviar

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
        ft.Column(
            controls=[
                ft.Text(
                    "Únete a Miauwopciones",
                    size=25,
                    weight=ft.FontWeight.W_800,
                    color=config.COLOR_TEXTO,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Crea tu cuenta de adoptante o de refugio.",
                    size=13,
                    color=config.COLOR_TEXTO_SUAVE,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=4,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        componentes.tarjeta(
            nombre,
            correo,
            rol,
            telefono,
            ciudad,
            clave,
            confirmar,
            crear,
            ft.Text(
                "Al registrarte aceptas el compromiso de adopción responsable "
                "y el cuidado de los gatitos.",
                size=10,
                color=config.COLOR_TEXTO_SUAVE,
                text_align=ft.TextAlign.CENTER,
            ),
            padding=20,
        ),
        ft.Row(
            controls=[
                ft.Text("¿Ya tienes cuenta?", size=12, color=config.COLOR_TEXTO_SUAVE),
                ft.TextButton(
                    text="Inicia sesión",
                    on_click=lambda e: ir_login(),
                    style=ft.ButtonStyle(color=config.COLOR_PRIMARIO),
                ),
            ],
            spacing=0,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )
