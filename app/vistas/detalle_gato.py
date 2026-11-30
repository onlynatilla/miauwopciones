"""Ficha detallada del gatito y flujo de solicitud de adopción."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores import gatos_ctrl
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def _hero(gato: dict, ancho: int) -> ft.Control:
    foto = (gato.get("foto_url") or "").strip()
    if not foto:
        return ft.Container(
            width=ancho,
            height=236,
            border_radius=22,
            bgcolor="#F1E8F7",
            alignment=ft.alignment.center,
            content=ft.Text("🐱", size=max(64, ancho * 0.3)),
        )
    return ft.Image(
        src=foto,
        width=ancho,
        height=236,
        fit=ft.ImageFit.COVER,
        border_radius=22,
        error_content=ft.Container(
            width=ancho,
            height=236,
            bgcolor="#F1E8F7",
            alignment=ft.alignment.center,
            content=ft.Text("🐱", size=max(64, ancho * 0.3)),
        ),
    )


def construir(
    page: ft.Page,
    *,
    gato: dict,
    token: str | None,
    usuario: dict | None,
    volver,
    ir_login,
) -> ft.Container:
    """Detalle del gatito; el botón de adopción cambia según sesión y estado."""
    # Intentamos traer la versión más reciente (por si otro usuario adoptó).
    try:
        gato = gatos_ctrl.obtener_gato(int(gato["id"]))
    except (ErrorApi, KeyError, TypeError, ValueError):
        pass

    estado = gato.get("estado", "disponible")
    disponible = estado == "disponible"
    es_adoptante = bool(usuario) and usuario.get("rol") == "adoptante"

    ancho = int(page.width or 380) - 44
    ancho = max(280, min(ancho, 520))

    def ir_al_login() -> None:
        componentes.snack(page, "Inicia sesión como adoptante para enviar tu solicitud.", error=True)
        ir_login()

    def abrir_dialogo(e=None) -> None:
        if not token or not usuario:
            ir_al_login()
            return
        if not es_adoptante:
            componentes.snack(page, "Solo las cuentas de adoptante pueden solicitar una adopción.", error=True)
            return
        if not disponible:
            componentes.snack(page, "Este gatito ya no está disponible para adopción.", error=True)
            return

        mensaje = componentes.campo(
            "Mensaje para el refugio (opcional)",
            hint="Cuéntales sobre tu hogar y tu experiencia con gatos...",
            multiline=True,
        )
        enviar = componentes.boton("Enviar solicitud", icono=ft.Icons.FAVORITE)
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Solicitar adopción", weight=ft.FontWeight.W_700),
            content=ft.Column(
                controls=[
                    ft.Text(
                        f"Vas a enviar una solicitud para adoptar a {gato.get('nombre', 'este gatito')}. "
                        "El refugio revisará tu mensaje y se pondrá en contacto contigo.",
                        size=12,
                        color=config.COLOR_TEXTO_SUAVE,
                    ),
                    mensaje,
                ],
                spacing=12,
                width=320,
                tight=True,
            ),
            actions=[
                ft.TextButton(
                    text="Cancelar",
                    on_click=lambda e: page.close(dialogo),
                    style=ft.ButtonStyle(color=config.COLOR_TEXTO_SUAVE),
                ),
                enviar,
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        def confirmar(e=None) -> None:
            enviar.disabled = True
            enviar.text = "Enviando..."
            page.update()
            try:
                gatos_ctrl.adoptar_gato(token, int(gato["id"]), (mensaje.value or "").strip())
            except ErrorApi as error:
                enviar.disabled = False
                enviar.text = "Enviar solicitud"
                page.update()
                componentes.snack(page, str(error), error=True)
                return
            page.close(dialogo)
            componentes.snack(
                page,
                f"¡Solicitud enviada para {gato.get('nombre', 'el gatito')}! "
                "El refugio revisará tu mensaje.",
                exito=True,
            )
            volver()

        enviar.on_click = confirmar
        page.open(dialogo)

    estado_texto = {
        "disponible": "Adoptar / Adquirir",
        "en_proceso": "Solicitud en proceso",
        "adoptado": "Ya fue adoptado",
    }.get(estado, "No disponible")

    boton_adoptar = componentes.boton(
        estado_texto,
        icono=ft.Icons.FAVORITE if disponible else ft.Icons.INFO_OUTLINE,
        alto=52,
        disabled=not disponible or (bool(usuario) and not es_adoptante),
    )
    if disponible and (not token or es_adoptante):
        boton_adoptar.on_click = abrir_dialogo

    return componentes.pantalla(
        componentes.encabezado(
            "Ficha del gatito",
            gato.get("refugio_nombre", ""),
            al_volver=volver,
        ),
        ft.Row(controls=[_hero(gato, ancho)], alignment=ft.MainAxisAlignment.CENTER),
        ft.Row(
            controls=[
                ft.Text(
                    gato.get("nombre", "Sin nombre"),
                    size=28,
                    weight=ft.FontWeight.W_800,
                    color=config.COLOR_TEXTO,
                    expand=True,
                ),
                componentes.etiqueta_estado(estado),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        componentes.datos_gato(gato),
        componentes.tarjeta(
            ft.Text(
                "Su historia",
                size=15,
                weight=ft.FontWeight.W_700,
                color=config.COLOR_TEXTO,
            ),
            ft.Text(
                gato.get("descripcion") or "Este gatito aún no tiene una descripción.",
                size=13,
                color=config.COLOR_TEXTO_SUAVE,
            ),
        ),
        componentes.tarjeta(
            ft.Row(
                controls=[
                    ft.Container(
                        width=42,
                        height=42,
                        border_radius=21,
                        bgcolor=ft.colors.with_opacity(0.12, config.COLOR_PRIMARIO),
                        alignment=ft.alignment.center,
                        content=ft.Icon(ft.Icons.HOME_OUTLINED, color=config.COLOR_PRIMARIO, size=20),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                gato.get("refugio_nombre", "Refugio"),
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=config.COLOR_TEXTO,
                            ),
                            ft.Text(
                                f"Publicado el {componentes.fecha_legible(gato.get('creado_en', ''))}",
                                size=11,
                                color=config.COLOR_TEXTO_SUAVE,
                            ),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ),
        ft.Container(
            bgcolor=ft.colors.with_opacity(0.08, config.COLOR_ACENTO),
            border_radius=14,
            padding=12,
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.INFO_OUTLINE, size=18, color=config.COLOR_ADVERTENCIA),
                    ft.Text(
                        "Adoptar es un compromiso de por vida. Asegúrate de contar con "
                        "espacio, tiempo y recursos para cuidar de tu nuevo compañero.",
                        size=11,
                        color=config.COLOR_TEXTO,
                        expand=True,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ),
        boton_adoptar,
        ft.TextButton(
            text="Volver al catálogo",
            on_click=lambda e: volver(),
            style=ft.ButtonStyle(color=config.COLOR_TEXTO_SUAVE),
        ),
    )
