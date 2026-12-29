import flet as ft

YESIL = "#1F4D3A"
KREM = "#FBF6E9"
KIRMIZI = "#B3261E"

VURGU = ft.Colors.PRIMARY
HATA = ft.Colors.ERROR
SOLUK = ft.Colors.ON_SURFACE_VARIANT
KART = ft.Colors.SURFACE_CONTAINER_LOWEST
CIZGI = ft.Colors.OUTLINE_VARIANT

ACIK_TEMA = ft.Theme(
    color_scheme_seed=YESIL,
    scaffold_bgcolor=KREM,
    color_scheme=ft.ColorScheme(
        primary=YESIL,
        error=KIRMIZI,
        surface=KREM,
        on_surface="#1C211E",
        on_surface_variant="#6B716C",
        outline_variant="#DDD8C8",
        surface_container_lowest="#FFFFFF",
        surface_container_low="#FFFFFF",
        surface_container="#FFFFFF",
        surface_container_high="#FFFDF7",
    ),
)
KOYU_TEMA = ft.Theme(
    color_scheme_seed=YESIL,
    scaffold_bgcolor="#121A16",
    color_scheme=ft.ColorScheme(
        primary="#8FD1AE",
        error="#F2A79F",
        surface="#121A16",
        on_surface="#E6E9E4",
        on_surface_variant="#A3ADA6",
        outline_variant="#34423A",
        surface_container_lowest="#1C2721",
        surface_container_low="#26342C",
        surface_container="#26342C",
        surface_container_high="#1F2B25",
    ),
)
