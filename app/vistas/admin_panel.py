"""Panel de administración: datos del sistema, mapa e IoT simulado.

El mapa es esquemático y funciona sin internet: las coordenadas se normalizan
dentro de un lienzo de Flet y se dibujan como marcadores.
"""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


def _metrica(titulo: str, valor: object, icono: str, color: str) -> ft.Container:
    return ft.Container(
        bgcolor=config.COLOR_SUPERFICIE,
        border=ft.border.all(1, config.COLOR_BORDE),
        border_radius=16,
        padding=12,
        expand=True,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(icono, size=15, color=color),
                        ft.Text(titulo, size=9, color=config.COLOR_TEXTO_SUAVE, expand=True),
                    ],
                    spacing=3,
                ),
                ft.Text(str(valor), size=22, weight=ft.FontWeight.W_700, color=color),
            ],
            spacing=3,
        ),
    )


def _seccion(titulo: str, filas: list[ft.Control]) -> ft.Container:
    return ft.Container(
        bgcolor=config.COLOR_SUPERFICIE,
        border_radius=16,
        padding=12,
        content=ft.Column(
            controls=[
                ft.Text(titulo, size=13, weight=ft.FontWeight.W_700, color=config.COLOR_TEXTO),
                *filas,
            ],
            spacing=6,
        ),
    )


def _fila(texto: str, valor: str) -> ft.Row:
    return ft.Row(
        controls=[
            ft.Text(texto, size=10, color=config.COLOR_TEXTO_SUAVE, expand=True),
            ft.Text(valor, size=10, color=config.COLOR_TEXTO, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
        ],
        spacing=6,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def construir(
    page: ft.Page,
    *,
    token: str,
    cargar_panel,
    cargar_ubicaciones,
    simular,
    volver,
) -> ft.Container:
    """Pantalla completa del administrador con mapa y datos del sistema."""
    panel: dict = {}
    error_carga: str | None = None
    seleccionado: int | None = None

    ancho = max(280, min(int(page.width or 430) - 44, 420))
    alto = 250

    resumen_column = ft.Column(spacing=10)
    mapa_column = ft.Column(spacing=10)
    datos_column = ft.Column(spacing=10)

    pestañas = ft.Tabs(
        selected_index=0,
        scrollable=True,
        indicator_color=config.COLOR_PRIMARIO,
        label_color=config.COLOR_PRIMARIO,
        unselected_label_color=config.COLOR_TEXTO_SUAVE,
        tabs=[
            ft.Tab(text="Resumen", content=ft.Container(content=resumen_column, padding=ft.padding.only(top=12))),
            ft.Tab(text="Mapa IoT", content=ft.Container(content=mapa_column, padding=ft.padding.only(top=12))),
            ft.Tab(text="Datos", content=ft.Container(content=datos_column, padding=ft.padding.only(top=12))),
        ],
        expand=True,
    )

    def gatos_con_ubicacion() -> list[dict]:
        return [
            gato
            for gato in panel.get("gatos_adoptados", [])
            if gato.get("dispositivo") is not None
        ]

    def pintar_resumen() -> None:
        if error_carga:
            resumen_column.controls = [
                componentes.estado_vacio("😿", "No pudimos cargar el panel", error_carga)
            ]
            return
        resumen = panel.get("resumen", {})
        resumen_column.controls = [
            ft.Row(
                controls=[
                    _metrica("Usuarios", resumen.get("usuarios", 0), ft.Icons.PEOPLE, config.COLOR_PRIMARIO),
                    _metrica("Refugios", resumen.get("refugios", 0), ft.Icons.HOME_OUTLINED, config.COLOR_INFO),
                    _metrica("Gatos", resumen.get("gatos", 0), ft.Icons.PETS, config.COLOR_ACENTO),
                ],
                spacing=8,
            ),
            ft.Row(
                controls=[
                    _metrica("Adoptados", resumen.get("gatos_adoptados", 0), ft.Icons.CHECK_CIRCLE, config.COLOR_EXITO),
                    _metrica("Pendientes", resumen.get("solicitudes_pendientes", 0), ft.Icons.HOURGLASS_TOP, config.COLOR_ADVERTENCIA),
                    _metrica("Collares", resumen.get("dispositivos_activos", 0), ft.Icons.LOCATION_ON, config.COLOR_PRIMARIO),
                ],
                spacing=8,
            ),
            _seccion(
                "Gatitos adoptados con collar",
                [
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.PETS, size=14, color=config.COLOR_PRIMARIO),
                            ft.Column(
                                controls=[
                                    ft.Text(gato.get("gato_nombre", ""), size=12, weight=ft.FontWeight.W_600),
                                    ft.Text(
                                        f"{gato.get('adoptante_nombre', '')} · "
                                        f"{gato['dispositivo'].get('dispositivo_id', '')}",
                                        size=10,
                                        color=config.COLOR_TEXTO_SUAVE,
                                    ),
                                ],
                                spacing=1,
                                expand=True,
                            ),
                            ft.TextButton(
                                "Ver mapa",
                                on_click=lambda e, gid=gato["gato_id"]: ver_en_mapa(gid),
                                style=ft.ButtonStyle(color=config.COLOR_PRIMARIO),
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    )
                    for gato in gatos_con_ubicacion()
                ]
                or [
                    ft.Text(
                        "Aún no hay gatos adoptados con collar IoT.",
                        size=11,
                        color=config.COLOR_TEXTO_SUAVE,
                    )
                ],
            ),
        ]

    def ver_en_mapa(gato_id: int) -> None:
        nonlocal seleccionado
        seleccionado = gato_id
        pintar_mapa()
        pestañas.selected_index = 1
        page.update()

    def limites(gatos: list[dict]) -> tuple[float, float, float, float]:
        lats = [g["dispositivo"]["lat"] for g in gatos]
        lons = [g["dispositivo"]["lon"] for g in gatos]
        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)
        if max_lat - min_lat < 0.01:
            min_lat -= 0.005
            max_lat += 0.005
        if max_lon - min_lon < 0.01:
            min_lon -= 0.005
            max_lon += 0.005
        return min_lat, max_lat, min_lon, max_lon

    def construir_mapa(gatos: list[dict]) -> ft.Container:
        min_lat, max_lat, min_lon, max_lon = limites(gatos)
        capas: list[ft.Control] = []

        # Cuadrícula y zonas: dan la apariencia de mapa sin depender de internet.
        for i in range(1, 6):
            x = ancho * i / 6
            capas.append(ft.Container(left=x, top=0, width=1, height=alto, bgcolor="#D5E6E0"))
            y = alto * i / 6
            capas.append(ft.Container(left=0, top=y, width=ancho, height=1, bgcolor="#D5E6E0"))
        capas.extend(
            [
                ft.Container(left=0, top=alto * 0.62, width=ancho, height=9, bgcolor="#BFE0E8"),
                ft.Container(left=ancho * 0.48, top=0, width=6, height=alto, bgcolor="#E4D9C8"),
                ft.Container(left=8, top=8, content=ft.Text("ZONA NORTE", size=8, color="#6B8C85")),
                ft.Container(left=8, top=alto - 20, content=ft.Text("ZONA SUR", size=8, color="#6B8C85")),
            ]
        )

        for gato in gatos:
            dispositivo = gato["dispositivo"]
            lat, lon = dispositivo["lat"], dispositivo["lon"]
            x = 18 + (lon - min_lon) / (max_lon - min_lon) * (ancho - 36)
            y = 18 + (max_lat - lat) / (max_lat - min_lat) * (alto - 36)
            activo = seleccionado == gato["gato_id"]
            color = config.COLOR_PRIMARIO if activo else config.COLOR_EXITO
            capas.append(
                ft.Container(
                    left=x - 13,
                    top=y - 13,
                    width=26,
                    height=26,
                    bgcolor=color,
                    border=ft.border.all(2, ft.Colors.WHITE),
                    border_radius=99,
                    alignment=ft.alignment.center,
                    content=ft.Text("🐾", size=12),
                    on_click=lambda e, gid=gato["gato_id"]: seleccionar(gid),
                )
            )
            capas.append(
                ft.Container(
                    left=x - 26,
                    top=y + 14,
                    content=ft.Text(
                        gato.get("gato_nombre", ""),
                        size=8,
                        color=config.COLOR_TEXTO,
                        weight=ft.FontWeight.W_600,
                    ),
                )
            )

        return ft.Container(
            width=ancho,
            height=alto,
            bgcolor="#EAF3EF",
            border=ft.border.all(1, config.COLOR_BORDE),
            border_radius=18,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Stack(controls=capas),
        )

    def seleccionar(gato_id: int) -> None:
        nonlocal seleccionado
        seleccionado = gato_id
        pintar_mapa()
        page.update()

    def pintar_mapa() -> None:
        nonlocal seleccionado
        gatos = gatos_con_ubicacion()
        if error_carga:
            mapa_column.controls = [
                componentes.estado_vacio("😿", "No pudimos cargar el mapa", error_carga)
            ]
            return
        if not gatos:
            mapa_column.controls = [
                componentes.estado_vacio(
                    "🗺️",
                    "Sin gatos localizados",
                    "Cuando un gato adoptado reporte su collar, aparecerá aquí.",
                )
            ]
            return

        if seleccionado is None or seleccionado not in {g["gato_id"] for g in gatos}:
            seleccionado = gatos[0]["gato_id"]
        actual = next(g for g in gatos if g["gato_id"] == seleccionado)
        dispositivo = actual["dispositivo"]

        mapa_column.controls = [
            construir_mapa(gatos),
            ft.Row(
                controls=[
                    ft.Icon(ft.Icons.LOCATION_ON, size=14, color=config.COLOR_EXITO),
                    ft.Text("Collar activo", size=10, color=config.COLOR_TEXTO_SUAVE),
                    ft.Text("●", size=8, color=config.COLOR_TEXTO_SUAVE),
                    ft.Icon(ft.Icons.PETS, size=14, color=config.COLOR_PRIMARIO),
                    ft.Text("Gato adoptado", size=10, color=config.COLOR_TEXTO_SUAVE),
                ],
                spacing=4,
            ),
            _seccion(
                f"{actual.get('gato_nombre', 'Gatito')} · última ubicación",
                [
                    _fila("Adoptante", actual.get("adoptante_nombre", "")),
                    _fila("Refugio", actual.get("refugio_nombre", "")),
                    _fila("Coordenadas", f"{dispositivo['lat']:.5f}, {dispositivo['lon']:.5f}"),
                    _fila("Precisión", f"± {dispositivo['precision_m']} m"),
                    _fila("Batería", f"{dispositivo['bateria']} %"),
                    _fila("Estado", dispositivo.get("estado", "")),
                    _fila("Actualizado", componentes.fecha_legible(dispositivo.get("actualizado_en", ""))),
                    ft.Row(
                        controls=[
                            componentes.boton(
                                "Ver historial",
                                icono=ft.Icons.HISTORY,
                                secundario=True,
                                alto=36,
                                expand=True,
                                on_click=lambda e: mostrar_historial(actual),
                            ),
                            componentes.boton(
                                "Simular lectura",
                                icono=ft.Icons.REFRESH,
                                alto=36,
                                expand=True,
                                on_click=lambda e: simular_lectura(actual["gato_id"]),
                            ),
                        ],
                        spacing=8,
                    ),
                ],
            ),
            ft.Text(
                "Mapa esquemático: los puntos se ubican según latitud y longitud.",
                size=9,
                color=config.COLOR_TEXTO_SUAVE,
                text_align=ft.TextAlign.CENTER,
            ),
        ]

    def mostrar_historial(gato: dict) -> None:
        try:
            filas = cargar_ubicaciones(token, int(gato["gato_id"]))
        except ErrorApi as error:
            componentes.snack(page, str(error), error=True)
            return
        controles = [
            ft.Row(
                controls=[
                    ft.Text(componentes.fecha_legible(f["registrado_en"]), size=10, expand=True),
                    ft.Text(f"{f['lat']:.5f}, {f['lon']:.5f}", size=10),
                    ft.Text(f"±{f['precision_m']}m", size=9, color=config.COLOR_TEXTO_SUAVE),
                ],
                spacing=6,
            )
            for f in filas
        ]
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Historial de {gato.get('gato_nombre', '')}", weight=ft.FontWeight.W_700),
            content=ft.Column(controls=controles or [ft.Text("Sin lecturas registradas.", size=11)], scroll=ft.ScrollMode.AUTO, width=320),
            actions=[
                ft.TextButton("Cerrar", on_click=lambda e: page.close(dialogo)),
            ],
        )
        page.open(dialogo)

    def simular_lectura(gato_id: int | None = None) -> None:
        try:
            simular(token, gato_id)
            recargar(silent=True)
            componentes.snack(page, "Nueva lectura IoT recibida.", exito=True)
        except ErrorApi as error:
            componentes.snack(page, str(error), error=True)

    def pintar_datos() -> None:
        if error_carga:
            datos_column.controls = [
                componentes.estado_vacio("😿", "No pudimos cargar los datos", error_carga)
            ]
            return

        def lista(titulo: str, items: list[dict], clave: str, valor: str) -> ft.Container:
            return _seccion(
                titulo,
                [_fila(item.get(clave, ""), str(item.get(valor, ""))) for item in items]
                or [ft.Text("Sin registros.", size=10, color=config.COLOR_TEXTO_SUAVE)],
            )

        datos_column.controls = [
            lista("Usuarios", panel.get("usuarios", []), "nombre", "rol"),
            lista("Refugios", panel.get("refugios", []), "nombre", "gatos_publicados"),
            lista("Gatitos", panel.get("gatos", []), "nombre", "estado"),
            lista("Solicitudes", panel.get("solicitudes", []), "gato_nombre", "estado"),
        ]

    def recargar(e=None, *, silent: bool = False) -> None:
        nonlocal panel, error_carga
        try:
            panel = cargar_panel(token)
            error_carga = None
        except ErrorApi as error:
            error_carga = str(error)
        pintar_resumen()
        pintar_mapa()
        pintar_datos()
        page.update()
        if error_carga and not silent:
            componentes.snack(page, error_carga, error=True)

    recargar(silent=True)

    return componentes.pantalla(
        componentes.encabezado(
            "Panel de administración",
            "Gatos adoptados, ubicación IoT y datos del sistema",
            al_volver=volver,
            acciones=[
                ft.IconButton(
                    icon=ft.Icons.REFRESH,
                    icon_color=config.COLOR_TEXTO,
                    tooltip="Actualizar panel",
                    on_click=recargar,
                )
            ],
        ),
        pestañas,
        espaciado=12,
    )
