"""Componentes visuales reutilizables de la app Flet.

Aquí viven los estilos compartidos (colores, tarjetas, botones, chips) para
que las vistas se concentren únicamente en su pantalla y sus callbacks.
"""

from __future__ import annotations

import flet as ft

from app import config
from app.seguridad import formatear_fecha


# --------------------------------------------------------------------------
# Mensajes y contenedores
# --------------------------------------------------------------------------
def snack(page: ft.Page, mensaje: str, *, error: bool = False, exito: bool = False) -> None:
    """Muestra un aviso flotante temporal."""
    if error:
        color = config.COLOR_ERROR
    elif exito:
        color = config.COLOR_EXITO
    else:
        color = config.COLOR_PRIMARIO

    page.open(
        ft.SnackBar(
            content=ft.Text(mensaje, color=ft.Colors.WHITE, size=13),
            bgcolor=color,
            duration=4000,
            behavior=ft.SnackBarBehavior.FLOATING,
        )
    )


def pantalla(*controles: ft.Control, padding: int = 22, espaciado: int = 16) -> ft.Container:
    """Contenedor raíz de una pantalla con scroll y fondo de la marca."""
    return ft.Container(
        expand=True,
        bgcolor=config.COLOR_FONDO,
        padding=ft.padding.symmetric(horizontal=padding, vertical=padding),
        content=ft.Column(
            controls=list(controles),
            spacing=espaciado,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )


def tarjeta(*controles: ft.Control, padding: int = 16, espaciado: int = 12) -> ft.Container:
    """Tarjeta blanca suave usada para agrupar formularios y fichas."""
    return ft.Container(
        bgcolor=config.COLOR_SUPERFICIE,
        border_radius=20,
        padding=padding,
        content=ft.Column(
            controls=list(controles),
            spacing=espaciado,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )


def encabezado(
    titulo: str,
    subtitulo: str = "",
    *,
    al_volver=None,
    acciones: list[ft.Control] | None = None,
) -> ft.Row:
    """Barra superior con botón de volver, títulos y acciones opcionales."""
    controles: list[ft.Control] = []

    if al_volver is not None:
        controles.append(
            ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                icon_color=config.COLOR_TEXTO,
                tooltip="Volver",
                on_click=lambda e: al_volver(),
            )
        )

    textos = [
        ft.Text(
            titulo,
            size=21,
            weight=ft.FontWeight.W_700,
            color=config.COLOR_TEXTO,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
    ]
    if subtitulo:
        textos.append(
            ft.Text(subtitulo, size=12, color=config.COLOR_TEXTO_SUAVE, max_lines=2)
        )

    controles.append(ft.Column(controls=textos, spacing=2, expand=True))
    if acciones:
        controles.append(ft.Row(controls=acciones, spacing=0, tight=True))

    return ft.Row(
        controls=controles,
        spacing=6,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def logo(tamano: int = 64, fondo: str = config.COLOR_SUPERFICIE) -> ft.Container:
    """Huella redonda de Miauwopciones."""
    return ft.Container(
        width=tamano,
        height=tamano,
        border_radius=tamano / 2,
        bgcolor=fondo,
        alignment=ft.alignment.center,
        content=ft.Text("🐾", size=tamano * 0.46),
    )


# --------------------------------------------------------------------------
# Formularios
# --------------------------------------------------------------------------
def campo(
    etiqueta: str,
    *,
    hint: str = "",
    password: bool = False,
    multiline: bool = False,
    keyboard_type: ft.KeyboardType | None = None,
    prefix_icon: str | None = None,
    value: str = "",
    on_change=None,
    on_submit=None,
    autofocus: bool = False,
    max_length: int | None = None,
) -> ft.TextField:
    """TextField con el estilo de la marca."""
    return ft.TextField(
        label=etiqueta,
        hint_text=hint,
        value=value,
        password=password,
        can_reveal_password=password,
        multiline=multiline,
        min_lines=4 if multiline else 1,
        max_lines=6 if multiline else 1,
        keyboard_type=keyboard_type,
        prefix_icon=prefix_icon,
        on_change=on_change,
        on_submit=on_submit,
        autofocus=autofocus,
        max_length=max_length,
        text_size=14,
        border_radius=14,
        filled=True,
        fill_color=config.COLOR_SUPERFICIE,
        border_color=config.COLOR_BORDE,
        focused_border_color=config.COLOR_PRIMARIO,
        cursor_color=config.COLOR_PRIMARIO,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=14),
    )


def boton(
    texto: str,
    on_click=None,
    *,
    icono: str | None = None,
    secundario: bool = False,
    expand: bool = False,
    alto: int = 48,
    disabled: bool = False,
) -> ft.Control:
    """Botón principal (morado) o secundario (contorno)."""
    estilo = ft.ButtonStyle(
        bgcolor=config.COLOR_SUPERFICIE if secundario else config.COLOR_PRIMARIO,
        color=config.COLOR_PRIMARIO if secundario else ft.Colors.WHITE,
        elevation=0,
        shape=ft.RoundedRectangleBorder(radius=14),
        side=ft.BorderSide(1, config.COLOR_PRIMARIO) if secundario else None,
        padding=ft.padding.symmetric(horizontal=18),
    )
    clase = ft.OutlinedButton if secundario else ft.ElevatedButton
    return clase(
        text=texto,
        icon=icono,
        on_click=on_click,
        height=alto,
        expand=expand,
        disabled=disabled,
        style=estilo,
    )


# --------------------------------------------------------------------------
# Chips e indicadores
# --------------------------------------------------------------------------
def chip(texto: str, *, icono: str | None = None, color: str = config.COLOR_PRIMARIO) -> ft.Container:
    controles: list[ft.Control] = []
    if icono:
        controles.append(ft.Icon(icono, size=13, color=color))
    controles.append(ft.Text(texto, size=11, color=color, weight=ft.FontWeight.W_600))

    return ft.Container(
        bgcolor=ft.colors.with_opacity(0.12, color),
        border_radius=99,
        padding=ft.padding.symmetric(horizontal=10, vertical=6),
        content=ft.Row(controls=controles, spacing=4, tight=True),
    )


def etiqueta_estado(estado: str) -> ft.Container:
    mapa = {
        "disponible": ("Disponible", config.COLOR_EXITO),
        "en_proceso": ("En proceso", config.COLOR_ADVERTENCIA),
        "adoptado": ("Adoptado", config.COLOR_TEXTO_SUAVE),
        "pendiente": ("Pendiente", config.COLOR_ADVERTENCIA),
        "aprobada": ("Aprobada", config.COLOR_EXITO),
        "rechazada": ("Rechazada", config.COLOR_ERROR),
    }
    texto, color = mapa.get(estado, (estado.replace("_", " ").capitalize(), config.COLOR_TEXTO_SUAVE))
    return chip(texto, color=color)


def formatear_edad(meses: int | str) -> str:
    try:
        total = int(meses)
    except (TypeError, ValueError):
        return "Edad desconocida"
    if total <= 0:
        return "Menos de 1 mes"
    if total < 12:
        return f"{total} {'mes' if total == 1 else 'meses'}"
    anios = total // 12
    resto = total % 12
    texto = f"{anios} {'año' if anios == 1 else 'años'}"
    if resto:
        texto += f" y {resto} {'mes' if resto == 1 else 'meses'}"
    return texto


def etiqueta_sexo(sexo: str) -> str:
    return "Macho" if sexo == "macho" else "Hembra"


def datos_gato(gato: dict) -> ft.Row:
    """Fila de chips con los datos principales del gatito."""
    return ft.Row(
        controls=[
            chip(formatear_edad(gato.get("edad_meses", 0)), icono=ft.Icons.CAKE, color=config.COLOR_ACENTO),
            chip(etiqueta_sexo(gato.get("sexo", "")), icono=ft.Icons.PETS, color=config.COLOR_PRIMARIO),
            chip(gato.get("raza") or "Mestizo", color=config.COLOR_INFO),
            chip("Vacunado" if gato.get("vacunado") else "Sin vacunas", color=config.COLOR_EXITO if gato.get("vacunado") else config.COLOR_TEXTO_SUAVE),
            chip("Esterilizado" if gato.get("esterilizado") else "Sin esterilizar", color=config.COLOR_EXITO if gato.get("esterilizado") else config.COLOR_TEXTO_SUAVE),
        ],
        wrap=True,
        spacing=6,
        run_spacing=6,
    )


# --------------------------------------------------------------------------
# Imágenes y tarjetas de gatitos
# --------------------------------------------------------------------------
def _marcador(ancho: int, alto: int) -> ft.Container:
    return ft.Container(
        width=ancho,
        height=alto,
        bgcolor="#F1E8F7",
        alignment=ft.alignment.center,
        content=ft.Text("🐱", size=max(20, min(ancho, alto) * 0.4)),
    )


def imagen_gato(gato: dict, *, ancho: int, alto: int, radio: int = 16) -> ft.Control:
    """Foto del gatito con marcador de huella si no hay URL o falla la carga."""
    foto = (gato.get("foto_url") or "").strip()
    if not foto:
        return ft.Container(
            width=ancho,
            height=alto,
            border_radius=radio,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=_marcador(ancho, alto),
        )
    return ft.Image(
        src=foto,
        width=ancho,
        height=alto,
        fit=ft.ImageFit.COVER,
        border_radius=radio,
        error_content=_marcador(ancho, alto),
    )


def tarjeta_gato(gato: dict, al_abrir) -> ft.Container:
    """Tarjeta del catálogo; al tocarla se abre la ficha del gatito."""
    return ft.Container(
        bgcolor=config.COLOR_SUPERFICIE,
        border_radius=18,
        padding=10,
        on_click=lambda e: al_abrir(gato),
        content=ft.Row(
            controls=[
                imagen_gato(gato, ancho=92, alto=92, radio=14),
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    gato.get("nombre", "Sin nombre"),
                                    size=16,
                                    weight=ft.FontWeight.W_700,
                                    color=config.COLOR_TEXTO,
                                    expand=True,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                etiqueta_estado(gato.get("estado", "disponible")),
                            ],
                            spacing=6,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Text(
                            f"{formatear_edad(gato.get('edad_meses', 0))} · "
                            f"{etiqueta_sexo(gato.get('sexo', ''))} · {gato.get('raza') or 'Mestizo'}",
                            size=11,
                            color=config.COLOR_TEXTO_SUAVE,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            gato.get("descripcion") or "Un gatito esperando por ti.",
                            size=11,
                            color=config.COLOR_TEXTO_SUAVE,
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.HOME_OUTLINED, size=12, color=config.COLOR_TEXTO_SUAVE),
                                ft.Text(
                                    gato.get("refugio_nombre", "Refugio"),
                                    size=10,
                                    color=config.COLOR_TEXTO_SUAVE,
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                            ],
                            spacing=3,
                            tight=True,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def tarjeta_solicitud(
    solicitud: dict,
    *,
    acciones: list[ft.Control] | None = None,
) -> ft.Container:
    """Tarjeta reutilizable para una solicitud de adopción.

    La usan tanto el panel del refugio como la vista "Mis solicitudes".
    """
    gato = {"foto_url": solicitud.get("gato_foto_url", "")}
    informacion: list[ft.Control] = [
        ft.Row(
            controls=[
                ft.Text(
                    solicitud.get("gato_nombre", "Gatito"),
                    size=15,
                    weight=ft.FontWeight.W_700,
                    color=config.COLOR_TEXTO,
                    expand=True,
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
                etiqueta_estado(solicitud.get("estado", "pendiente")),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        ft.Row(
            controls=[
                ft.Icon(ft.Icons.PERSON_OUTLINE, size=13, color=config.COLOR_TEXTO_SUAVE),
                ft.Text(
                    f"Postulada por {solicitud.get('adoptante_nombre', 'Adoptante')}",
                    size=11,
                    color=config.COLOR_TEXTO_SUAVE,
                    expand=True,
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
            ],
            spacing=4,
        ),
        ft.Row(
            controls=[
                ft.Icon(ft.Icons.CALENDAR_MONTH, size=13, color=config.COLOR_TEXTO_SUAVE),
                ft.Text(
                    f"Enviada el {fecha_legible(solicitud.get('creado_en', ''))}",
                    size=11,
                    color=config.COLOR_TEXTO_SUAVE,
                ),
            ],
            spacing=4,
        ),
        ft.Text(
            solicitud.get("mensaje") or "El adoptante no dejó un mensaje.",
            size=12,
            color=config.COLOR_TEXTO,
            max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
    ]

    if solicitud.get("gato_estado"):
        informacion.append(
            ft.Row(
                controls=[
                    ft.Text("Estado del gatito:", size=10, color=config.COLOR_TEXTO_SUAVE),
                    etiqueta_estado(solicitud["gato_estado"]),
                ],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )

    if solicitud.get("revisado_en"):
        informacion.append(
            ft.Text(
                f"Revisada el {fecha_legible(solicitud['revisado_en'])}",
                size=10,
                color=config.COLOR_TEXTO_SUAVE,
            )
        )

    if acciones:
        informacion.append(ft.Row(controls=acciones, spacing=8, wrap=True))

    return ft.Container(
        bgcolor=config.COLOR_SUPERFICIE,
        border_radius=18,
        padding=12,
        content=ft.Row(
            controls=[
                imagen_gato(gato, ancho=76, alto=90, radio=14),
                ft.Column(controls=informacion, spacing=6, expand=True),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def estado_vacio(emoji: str, titulo: str, subtitulo: str = "") -> ft.Container:
    textos = [
        ft.Text(emoji, size=46),
        ft.Text(
            titulo,
            size=16,
            weight=ft.FontWeight.W_600,
            color=config.COLOR_TEXTO,
            text_align=ft.TextAlign.CENTER,
        ),
    ]
    if subtitulo:
        textos.append(
            ft.Text(
                subtitulo,
                size=12,
                color=config.COLOR_TEXTO_SUAVE,
                text_align=ft.TextAlign.CENTER,
            )
        )
    return ft.Container(
        bgcolor=config.COLOR_SUPERFICIE,
        border_radius=18,
        padding=28,
        content=ft.Column(
            controls=textos,
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def fecha_legible(iso: str) -> str:
    return formatear_fecha(iso)
