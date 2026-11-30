"""Catálogo principal de gatitos disponibles."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores import gatos_ctrl
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def _dropdown_sexo() -> ft.Dropdown:
    return ft.Dropdown(
        label="Sexo",
        value="todos",
        options=[
            ft.dropdown.Option(key="todos", text="Todos"),
            ft.dropdown.Option(key="macho", text="Machos"),
            ft.dropdown.Option(key="hembra", text="Hembras"),
        ],
        text_size=13,
        border_radius=14,
        filled=True,
        fill_color=config.COLOR_SUPERFICIE,
        border_color=config.COLOR_BORDE,
        focused_border_color=config.COLOR_PRIMARIO,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=8),
    )


def construir(
    page: ft.Page,
    *,
    token: str | None,
    usuario: dict | None,
    al_abrir_gato,
    al_publicar,
    cerrar_sesion,
    ir_login,
    ir_panel_refugio,
    ir_mis_solicitudes,
    ir_panel_admin,
) -> ft.Container:
    """Lista de gatitos con búsqueda local y acceso a la ficha de cada uno."""
    gatos: list[dict] = []
    error_carga: str | None = None

    try:
        gatos = gatos_ctrl.listar_gatos(token)
    except ErrorApi as error:
        error_carga = str(error)

    lista = ft.Column(spacing=12)
    resumen = ft.Text("", size=12, color=config.COLOR_TEXTO_SUAVE)
    buscador = componentes.campo(
        "Buscar por nombre, raza o refugio",
        prefix_icon=ft.Icons.SEARCH,
        on_change=lambda e: pintar(True),
    )
    filtro_sexo = _dropdown_sexo()

    def filtrados() -> list[dict]:
        texto = (buscador.value or "").strip().lower()
        sexo = filtro_sexo.value or "todos"
        resultado = []
        for gato in gatos:
            if sexo != "todos" and gato.get("sexo") != sexo:
                continue
            if texto:
                contenidos = " ".join(
                    str(gato.get(campo, ""))
                    for campo in ("nombre", "raza", "descripcion", "refugio_nombre")
                ).lower()
                if texto not in contenidos:
                    continue
            resultado.append(gato)
        return resultado

    def pintar(actualizar: bool = True) -> None:
        resultados = filtrados()
        resumen.value = f"{len(resultados)} de {len(gatos)} gatito(s) en el catálogo"

        if error_carga:
            lista.controls = [
                componentes.estado_vacio(
                    "😿",
                    "No pudimos cargar el catálogo",
                    f"{error_carga}\n\nVerifica que la API esté en ejecución y reintenta.",
                )
            ]
        elif not gatos:
            lista.controls = [
                componentes.estado_vacio(
                    "🐾",
                    "Aún no hay gatitos publicados",
                    "Cuando un refugio publique un gatito, aparecerá aquí.",
                )
            ]
        elif not resultados:
            lista.controls = [
                componentes.estado_vacio(
                    "🔍",
                    "Sin resultados",
                    "Prueba con otro nombre, raza o filtro.",
                )
            ]
        else:
            lista.controls = [componentes.tarjeta_gato(gato, al_abrir_gato) for gato in resultados]

        if actualizar:
            page.update()

    def recargar(e=None) -> None:
        nonlocal gatos, error_carga
        try:
            gatos = gatos_ctrl.listar_gatos(token)
            error_carga = None
            componentes.snack(page, "Catálogo actualizado.", exito=True)
        except ErrorApi as error:
            error_carga = str(error)
        pintar()

    nombre_pila = (usuario or {}).get("nombre", "adoptante").split(" ")[0]
    es_refugio = bool(usuario) and usuario.get("rol") in ("refugio", "admin")

    acciones: list[ft.Control] = [
        ft.IconButton(
            icon=ft.Icons.REFRESH,
            icon_color=config.COLOR_TEXTO,
            tooltip="Actualizar catálogo",
            on_click=recargar,
        )
    ]
    if token:
        acciones.append(
            ft.IconButton(
                icon=ft.Icons.LOGOUT,
                icon_color=config.COLOR_ERROR,
                tooltip="Cerrar sesión",
                on_click=lambda e: cerrar_sesion(),
            )
        )
    else:
        acciones.append(
            ft.TextButton(
                text="Ingresar",
                on_click=lambda e: ir_login(),
                style=ft.ButtonStyle(color=config.COLOR_PRIMARIO),
            )
        )

    encabezado = ft.Row(
        controls=[
            componentes.logo(42),
            ft.Column(
                controls=[
                    ft.Text(
                        f"Hola, {nombre_pila}" if token else "Gatitos en adopción",
                        size=18,
                        weight=ft.FontWeight.W_700,
                        color=config.COLOR_TEXTO,
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(
                        "Encuentra a tu próximo compañero"
                        if token
                        else "Explora el catálogo y enamórate",
                        size=11,
                        color=config.COLOR_TEXTO_SUAVE,
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                ],
                spacing=1,
                expand=True,
            ),
            ft.Row(controls=acciones, spacing=0, tight=True),
        ],
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    controles: list[ft.Control] = [
        encabezado,
        ft.Row(
            controls=[
                ft.Container(content=buscador, expand=True),
                ft.Container(content=filtro_sexo, width=118),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        resumen,
    ]

    # Accesos directos del flujo de adopción (Semana 2).
    if token:
        accesos: list[ft.Control] = []
        if es_refugio:
            accesos.append(
                componentes.boton(
                    "Panel del refugio",
                    icono=ft.Icons.DASHBOARD,
                    secundario=True,
                    alto=42,
                    expand=True,
                    on_click=lambda e: ir_panel_refugio(),
                )
            )
        else:
            accesos.append(
                componentes.boton(
                    "Mis solicitudes",
                    icono=ft.Icons.FACT_CHECK,
                    secundario=True,
                    alto=42,
                    expand=True,
                    on_click=lambda e: ir_mis_solicitudes(),
                )
            )
        if bool(usuario) and usuario.get("rol") == "admin":
            accesos.append(
                componentes.boton(
                    "Panel de administración",
                    icono=ft.Icons.DASHBOARD,
                    secundario=True,
                    alto=42,
                    expand=True,
                    on_click=lambda e: ir_panel_admin(),
                )
            )
        controles.append(ft.Row(controls=accesos, spacing=8))

    if token and es_refugio:
        controles.append(
            componentes.boton(
                "Publicar un gatito",
                icono=ft.Icons.ADD,
                on_click=lambda e: al_publicar(),
            )
        )

    if not token:
        controles.append(
            ft.Container(
                bgcolor=ft.colors.with_opacity(0.08, config.COLOR_PRIMARIO),
                border_radius=14,
                padding=12,
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.FAVORITE, size=18, color=config.COLOR_PRIMARIO),
                        ft.Text(
                            "Inicia sesión para enviar solicitudes de adopción.",
                            size=11,
                            color=config.COLOR_TEXTO,
                            expand=True,
                        ),
                        ft.TextButton(
                            text="Ingresar",
                            on_click=lambda e: ir_login(),
                            style=ft.ButtonStyle(color=config.COLOR_PRIMARIO),
                        ),
                    ],
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            )
        )

    controles.append(lista)
    controles.append(
        ft.Text(
            "Los gatitos en proceso tienen una solicitud en revisión por el refugio.",
            size=10,
            color=config.COLOR_TEXTO_SUAVE,
            text_align=ft.TextAlign.CENTER,
        )
    )

    pintar(actualizar=False)
    return componentes.pantalla(*controles)
