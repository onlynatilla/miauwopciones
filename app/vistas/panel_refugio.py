"""Panel del refugio: solicitudes recibidas y decisiones de adopción."""

from __future__ import annotations

import flet as ft

from app import config
from app.controladores.cliente_api import ErrorApi
from app.vistas import componentes


FILTROS = [
    ("todas", "Todas"),
    ("pendiente", "Pendientes"),
    ("aprobada", "Aprobadas"),
    ("rechazada", "Rechazadas"),
]


def _tarjeta_metrica(titulo: str, icono: str, color: str) -> ft.Container:
    """Tarjeta compacta con una métrica del refugio."""
    valor = ft.Text("0", size=24, weight=ft.FontWeight.W_700, color=color)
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
                        ft.Icon(icono, size=16, color=color),
                        ft.Text(titulo, size=10, color=config.COLOR_TEXTO_SUAVE, expand=True),
                    ],
                    spacing=4,
                ),
                valor,
            ],
            spacing=4,
        ),
    )


class _Metricas:
    """Contenedor de las tres tarjetas de resumen y sus valores."""

    def __init__(self) -> None:
        self.pendientes = _tarjeta_metrica("Pendientes", ft.Icons.HOURGLASS_TOP, config.COLOR_ADVERTENCIA)
        self.aprobadas = _tarjeta_metrica("Aprobadas", ft.Icons.CHECK_CIRCLE, config.COLOR_EXITO)
        self.activos = _tarjeta_metrica("Gatitos activos", ft.Icons.PETS, config.COLOR_PRIMARIO)
        self.fila = ft.Row(controls=[self.pendientes, self.aprobadas, self.activos], spacing=8)

    @staticmethod
    def _valor(tarjeta: ft.Container) -> ft.Text:
        columna = tarjeta.content
        return columna.controls[1]

    def actualizar(self, datos: dict) -> None:
        self._valor(self.pendientes).value = datos.get("solicitudes_pendientes", 0)
        self._valor(self.aprobadas).value = datos.get("solicitudes_aprobadas", 0)
        self._valor(self.activos).value = (
            datos.get("gatos_en_proceso", 0) + datos.get("gatos_adoptados", 0)
        )


def construir(
    page: ft.Page,
    *,
    token: str,
    listar_recibidas,
    listar_resumen,
    aprobar,
    rechazar,
    volver,
) -> ft.Container:
    """Panel con resumen, filtro por estado y botones de aprobación/rechazo.

    Las funciones de negocio se inyectan desde ``main.py``: la vista no
    importa controladores ni conoce los detalles de la sesión.
    """
    solicitudes: list[dict] = []
    filtro_actual = "todas"
    error_carga: str | None = None

    metricas = _Metricas()
    lista = ft.Column(spacing=12)
    total = ft.Text("", size=11, color=config.COLOR_TEXTO_SUAVE)
    filtro = ft.Dropdown(
        label="Filtrar solicitudes",
        value="todas",
        options=[ft.dropdown.Option(key=clave, text=etiqueta) for clave, etiqueta in FILTROS],
        on_change=lambda e: cambiar_filtro(e.control.value or "todas"),
        text_size=13,
        border_radius=14,
        filled=True,
        fill_color=config.COLOR_SUPERFICIE,
        border_color=config.COLOR_BORDE,
        focused_border_color=config.COLOR_PRIMARIO,
        content_padding=ft.padding.symmetric(horizontal=12, vertical=6),
    )

    def cargar_resumen() -> None:
        """Actualiza las métricas; si falla, el panel sigue siendo útil."""
        try:
            metricas.actualizar(listar_resumen(token))
            page.update()
        except ErrorApi:
            pass

    def pintar() -> None:
        if error_carga:
            lista.controls = [
                componentes.estado_vacio(
                    "😿",
                    "No pudimos cargar las solicitudes",
                    f"{error_carga}\n\nVerifica que la API esté en ejecución y reintenta.",
                )
            ]
            total.value = ""
            page.update()
            return

        total.value = f"{len(solicitudes)} solicitud(es) · {filtro.value or 'todas'}"

        if not solicitudes:
            mensajes = {
                "pendiente": ("⌛", "No hay solicitudes pendientes", "Las nuevas solicitudes aparecerán aquí."),
                "aprobada": ("✅", "Aún no hay solicitudes aprobadas", "Cuando apruebes una adopción, aparecerá aquí."),
                "rechazada": ("📁", "Aún no hay solicitudes rechazadas", "Las decisiones negativas quedarán registradas aquí."),
            }
            emoji, titulo, subtitulo = mensajes.get(
                filtro_actual,
                ("📭", "Todavía no recibiste solicitudes", "Cuando un adoptante envíe una solicitud, aparecerá aquí."),
            )
            lista.controls = [componentes.estado_vacio(emoji, titulo, subtitulo)]
            page.update()
            return

        tarjetas: list[ft.Control] = []
        for solicitud in solicitudes:
            acciones: list[ft.Control] = []
            if solicitud.get("estado") == "pendiente":
                aprobar_boton = componentes.boton(
                    "Aprobar",
                    icono=ft.Icons.CHECK,
                    alto=36,
                )
                rechazar_boton = componentes.boton(
                    "Rechazar",
                    icono=ft.Icons.CLOSE,
                    secundario=True,
                    alto=36,
                )
                aprobar_boton.on_click = lambda e, s=solicitud, b=aprobar_boton: confirmar(s, True, b)
                rechazar_boton.on_click = lambda e, s=solicitud, b=rechazar_boton: confirmar(s, False, b)
                acciones = [aprobar_boton, rechazar_boton]
            tarjetas.append(componentes.tarjeta_solicitud(solicitud, acciones=acciones))
        lista.controls = tarjetas
        page.update()

    def confirmar(solicitud: dict, aprobada: bool, boton: ft.Control) -> None:
        """Pide confirmación antes de aprobar o rechazar una solicitud."""
        nombre = solicitud.get("gato_nombre", "este gatito")
        adoptante = solicitud.get("adoptante_nombre", "el adoptante")
        if aprobada:
            titulo = "Aprobar adopción"
            cuerpo = (
                f"¿Aprobar la solicitud de {adoptante} para adoptar a {nombre}? "
                "El gatito pasará a 'adoptado' y se rechazarán las demás solicitudes pendientes."
            )
            texto_boton = "Sí, aprobar"
        else:
            titulo = "Rechazar solicitud"
            cuerpo = (
                f"¿Rechazar la solicitud de {adoptante} para adoptar a {nombre}? "
                "El gatito volverá al catálogo si no queda otra solicitud pendiente."
            )
            texto_boton = "Sí, rechazar"

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(titulo, weight=ft.FontWeight.W_700),
            content=ft.Text(cuerpo, size=12, color=config.COLOR_TEXTO_SUAVE),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: cancelar(),
                    style=ft.ButtonStyle(color=config.COLOR_TEXTO_SUAVE),
                ),
                ft.TextButton(texto_boton, on_click=lambda e: aceptar()),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        def cancelar() -> None:
            boton.disabled = False
            page.close(dialogo)
            page.update()

        def aceptar() -> None:
            boton.disabled = True
            page.update()
            try:
                if aprobada:
                    actualizada = aprobar(token, int(solicitud["id"]))
                else:
                    actualizada = rechazar(token, int(solicitud["id"]))
            except ErrorApi as error:
                boton.disabled = False
                page.close(dialogo)
                page.update()
                componentes.snack(page, str(error), error=True)
                return

            page.close(dialogo)
            componentes.snack(
                page,
                "¡Adopción aprobada!" if aprobada else "Solicitud rechazada.",
                exito=True,
            )
            # Si el filtro activo ya no coincide con el nuevo estado, se oculta
            # la tarjeta al recargar; por eso se vuelve a consultar al servidor.
            recargar(silent=True)

        page.open(dialogo)

    def cambiar_filtro(nuevo: str) -> None:
        nonlocal solicitudes, filtro_actual, error_carga
        filtro_actual = nuevo
        filtro.value = nuevo
        try:
            solicitudes = listar_recibidas(token, None if nuevo == "todas" else nuevo)
            error_carga = None
        except ErrorApi as error:
            error_carga = str(error)
        pintar()

    def recargar(e=None, *, silent: bool = False) -> None:
        cambiar_filtro(filtro_actual)
        try:
            metricas.actualizar(listar_resumen(token))
            page.update()
        except ErrorApi as error:
            if not silent:
                componentes.snack(page, str(error), error=True)

    # Carga inicial.
    try:
        solicitudes = listar_recibidas(token)
    except ErrorApi as error:
        error_carga = str(error)
    cargar_resumen()
    pintar()

    return componentes.pantalla(
        componentes.encabezado(
            "Panel del refugio",
            "Revisa y decide sobre las solicitudes recibidas",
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
        metricas.fila,
        ft.Row(controls=[ft.Container(content=filtro, expand=True)]),
        total,
        lista,
        espaciado=14,
    )
