"""Formulario para que un refugio publique un gatito en adopción."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores import gatos_ctrl
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def construir(
    page: ft.Page,
    *,
    token: str | None,
    usuario: dict | None,
    volver,
    al_crear,
) -> ft.Container:
    """Alta de gatito; solo disponible para cuentas de refugio o admin."""
    if not token or not usuario or usuario.get("rol") not in ("refugio", "admin"):
        return componentes.pantalla(
            componentes.encabezado("Publicar gatito", al_volver=volver),
            componentes.estado_vacio(
                "🔒",
                "Acceso restringido",
                "Solo las cuentas de refugio o administrador pueden publicar gatitos.",
            ),
            componentes.boton("Volver al catálogo", on_click=lambda e: volver(), secundario=True),
        )

    nombre = componentes.campo(
        "Nombre del gatito",
        hint="Michi",
        prefix_icon=ft.Icons.PETS,
        autofocus=True,
    )
    edad = componentes.campo(
        "Edad en meses",
        hint="8",
        keyboard_type=ft.KeyboardType.NUMBER,
        prefix_icon=ft.Icons.CAKE,
    )
    edad.input_filter = ft.NumbersOnlyInputFilter()

    sexo = ft.Dropdown(
        label="Sexo",
        hint_text="Selecciona una opción",
        options=[
            ft.dropdown.Option(key="macho", text="Macho"),
            ft.dropdown.Option(key="hembra", text="Hembra"),
        ],
        text_size=14,
        border_radius=14,
        filled=True,
        fill_color=config.COLOR_SUPERFICIE,
        border_color=config.COLOR_BORDE,
        focused_border_color=config.COLOR_PRIMARIO,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=8),
    )
    raza = componentes.campo(
        "Raza",
        hint="Criollo, Siamés, Mestizo...",
        value="Mestizo",
    )
    descripcion = componentes.campo(
        "Descripción",
        hint="Cuéntanos cómo es su personalidad, sus gustos y cuidados especiales...",
        multiline=True,
    )
    foto = componentes.campo(
        "URL de una foto (opcional)",
        hint="https://...",
        prefix_icon=ft.Icons.LINK,
        keyboard_type=ft.KeyboardType.URL,
    )
    vacunado = ft.Switch(
        label="Está vacunado",
        value=False,
        active_color=config.COLOR_PRIMARIO,
    )
    esterilizado = ft.Switch(
        label="Está esterilizado",
        value=False,
        active_color=config.COLOR_PRIMARIO,
    )
    publicar = componentes.boton("Publicar gatito", icono=ft.Icons.ADD, alto=50)

    def enviar(e=None) -> None:
        nombre_txt = (nombre.value or "").strip()
        if len(nombre_txt) < 1:
            componentes.snack(page, "Escribe el nombre del gatito.", error=True)
            nombre.focus()
            return

        try:
            edad_num = int((edad.value or "0").strip() or "0")
        except ValueError:
            componentes.snack(page, "La edad debe ser un número entero de meses.", error=True)
            edad.focus()
            return
        if edad_num < 0 or edad_num > 360:
            componentes.snack(page, "La edad debe estar entre 0 y 360 meses.", error=True)
            edad.focus()
            return
        if not sexo.value:
            componentes.snack(page, "Selecciona el sexo del gatito.", error=True)
            return

        datos = {
            "nombre": nombre_txt,
            "edad_meses": edad_num,
            "sexo": sexo.value,
            "raza": (raza.value or "Mestizo").strip(),
            "descripcion": (descripcion.value or "").strip(),
            "foto_url": (foto.value or "").strip(),
            "vacunado": bool(vacunado.value),
            "esterilizado": bool(esterilizado.value),
        }

        publicar.disabled = True
        publicar.text = "Publicando..."
        page.update()
        try:
            gato = gatos_ctrl.crear_gato(token, datos)
        except ErrorApi as error:
            componentes.snack(page, str(error), error=True)
            return
        finally:
            publicar.disabled = False
            publicar.text = "Publicar gatito"
            page.update()

        al_crear(gato)

    publicar.on_click = enviar

    return componentes.pantalla(
        componentes.encabezado(
            "Publicar un gatito",
            "Completa la ficha para que encuentre familia",
            al_volver=volver,
        ),
        componentes.tarjeta(
            ft.Text(
                "Datos del gatito",
                size=15,
                weight=ft.FontWeight.W_700,
                color=config.COLOR_TEXTO,
            ),
            nombre,
            ft.Row(
                controls=[
                    ft.Container(content=edad, expand=True),
                    ft.Container(content=sexo, expand=True),
                ],
                spacing=8,
            ),
            raza,
            descripcion,
            foto,
            ft.Column(
                controls=[vacunado, esterilizado],
                spacing=0,
            ),
            publicar,
            padding=20,
        ),
        ft.Container(
            bgcolor=ft.colors.with_opacity(0.08, config.COLOR_INFO),
            border_radius=14,
            padding=12,
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.INFO_OUTLINE, size=18, color=config.COLOR_INFO),
                    ft.Text(
                        "El gatito se publicará como «Disponible». Cuando alguien envíe "
                        "una solicitud, cambiará automáticamente a «En proceso».",
                        size=11,
                        color=config.COLOR_TEXTO,
                        expand=True,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ),
    )
