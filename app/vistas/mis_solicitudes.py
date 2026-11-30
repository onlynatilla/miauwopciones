"""Vista del adoptante: estado de las solicitudes que ha enviado."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def construir(
    page: ft.Page,
    *,
    token: str,
    listar_mias,
    volver,
    ver_catalogo,
) -> ft.Container:
    """Lista las solicitudes del adoptante con su estado actual.

    Un mismo gatito puede tener varias solicitudes históricas; todas se
    muestran para que el adoptante entienda qué pasó con cada postulación.
    """
    solicitudes: list[dict] = []
    error_carga: str | None = None

    lista = ft.Column(spacing=12)
    resumen = ft.Text("", size=11, color=config.COLOR_TEXTO_SUAVE)

    def pintar() -> None:
        if error_carga:
            lista.controls = [
                componentes.estado_vacio(
                    "😿",
                    "No pudimos cargar tus solicitudes",
                    f"{error_carga}\n\nVerifica que la API esté en ejecución y reintenta.",
                )
            ]
            resumen.value = ""
        elif not solicitudes:
            lista.controls = [
                componentes.estado_vacio(
                    "🐾",
                    "Aún no has enviado solicitudes",
                    "Explora el catálogo y elige al gatito que quieres adoptar.",
                )
            ]
            resumen.value = ""
            lista.controls.append(
                ft.Row(
                    controls=[
                        componentes.boton(
                            "Ver gatitos",
                            icono=ft.Icons.PETS,
                            on_click=lambda e: ver_catalogo(),
                        )
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            )
        else:
            pendientes = sum(1 for s in solicitudes if s.get("estado") == "pendiente")
            aprobadas = sum(1 for s in solicitudes if s.get("estado") == "aprobada")
            resumen.value = (
                f"{len(solicitudes)} solicitud(es) · {pendientes} pendiente(s) · {aprobadas} aprobada(s)"
            )
            lista.controls = [componentes.tarjeta_solicitud(s) for s in solicitudes]
        page.update()

    def recargar(e=None) -> None:
        nonlocal solicitudes, error_carga
        try:
            solicitudes = listar_mias(token)
            error_carga = None
            componentes.snack(page, "Solicitudes actualizadas.", exito=True)
        except ErrorApi as error:
            error_carga = str(error)
        pintar()

    try:
        solicitudes = listar_mias(token)
    except ErrorApi as error:
        error_carga = str(error)
    pintar()

    return componentes.pantalla(
        componentes.encabezado(
            "Mis solicitudes",
            "Sigue el estado de tus adopciones",
            al_volver=volver,
            acciones=[
                ft.IconButton(
                    icon=ft.Icons.REFRESH,
                    icon_color=config.COLOR_TEXTO,
                    tooltip="Actualizar solicitudes",
                    on_click=recargar,
                )
            ],
        ),
        ft.Container(
            bgcolor=ft.colors.with_opacity(0.08, config.COLOR_PRIMARIO),
            border_radius=14,
            padding=12,
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.FACT_CHECK, size=18, color=config.COLOR_PRIMARIO),
                    ft.Text(
                        "El refugio revisará cada solicitud. Aquí verás si fue aprobada o rechazada.",
                        size=11,
                        color=config.COLOR_TEXTO,
                        expand=True,
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ),
        resumen,
        lista,
        espaciado=14,
    )
