"""Pantalla de bienvenida con el branding de Miauwopciones."""

from __future__ import annotations

import flet as ft

from app import config
from app.vistas import componentes


def _boton_claro(texto: str, icono: str, on_click, *, contorno: bool = False) -> ft.Control:
    estilo = ft.ButtonStyle(
        bgcolor=ft.Colors.TRANSPARENT if contorno else ft.Colors.WHITE,
        color=ft.Colors.WHITE if contorno else config.COLOR_PRIMARIO,
        elevation=0,
        side=ft.BorderSide(1.5, ft.Colors.WHITE) if contorno else None,
        shape=ft.RoundedRectangleBorder(radius=14),
    )
    clase = ft.OutlinedButton if contorno else ft.ElevatedButton
    return clase(
        text=texto,
        icon=icono,
        on_click=on_click,
        height=50,
        width=300,
        style=estilo,
    )


def construir(page: ft.Page, *, ir_login, ir_registro, ver_catalogo) -> ft.Container:
    """Splash inicial: presentación, acceso y exploración como invitado."""
    botones = ft.Column(
        controls=[
            _boton_claro("Iniciar sesión", ft.Icons.LOGIN, lambda e: ir_login()),
            _boton_claro("Crear mi cuenta", ft.Icons.PERSON_ADD_ALT_1, lambda e: ir_registro(), contorno=True),
            ft.TextButton(
                text="Ver gatitos sin cuenta  →",
                on_click=lambda e: ver_catalogo(),
                style=ft.ButtonStyle(color=ft.Colors.WHITE),
            ),
        ],
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    return ft.Container(
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=[config.COLOR_PRIMARIO_OSCURO, config.COLOR_PRIMARIO, "#B79CD6"],
        ),
        padding=ft.padding.symmetric(horizontal=28, vertical=36),
        content=ft.Column(
            controls=[
                ft.Container(
                    width=132,
                    height=132,
                    border_radius=66,
                    bgcolor=ft.colors.with_opacity(0.16, ft.Colors.WHITE),
                    alignment=ft.alignment.center,
                    content=ft.Container(
                        width=108,
                        height=108,
                        border_radius=54,
                        bgcolor=ft.Colors.WHITE,
                        alignment=ft.alignment.center,
                        content=ft.Text("🐾", size=52),
                    ),
                ),
                ft.Container(height=4),
                ft.Text(
                    config.APP_NOMBRE,
                    size=40,
                    weight=ft.FontWeight.W_800,
                    color=ft.Colors.WHITE,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    config.APP_ESLOGAN,
                    size=15,
                    color=ft.colors.with_opacity(0.85, ft.Colors.WHITE),
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=6),
                ft.Row(
                    controls=[
                        ft.Container(
                            height=1,
                            width=40,
                            bgcolor=ft.colors.with_opacity(0.45, ft.Colors.WHITE),
                        ),
                        ft.Text("Adopta, no compres", size=12, color=ft.colors.with_opacity(0.9, ft.Colors.WHITE)),
                        ft.Container(
                            height=1,
                            width=40,
                            bgcolor=ft.colors.with_opacity(0.45, ft.Colors.WHITE),
                        ),
                    ],
                    spacing=10,
                    alignment=ft.MainAxisAlignment.CENTER,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(height=10),
                botones,
                ft.Container(height=14),
                ft.Text(
                    "Refugios y adoptantes en un solo lugar:\npublica, descubre y adopta con responsabilidad.",
                    size=11,
                    color=ft.colors.with_opacity(0.75, ft.Colors.WHITE),
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=6),
                ft.Text(
                    f"{config.FASE} · v{config.APP_VERSION}",
                    size=10,
                    color=ft.colors.with_opacity(0.55, ft.Colors.WHITE),
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=8,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )
