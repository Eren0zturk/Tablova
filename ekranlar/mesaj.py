import flet as ft

from renkler import KIRMIZI


def hata_goster(page, metin):
    mesaj = ft.SnackBar(
        content=ft.Text(metin, color="white"),
        bgcolor=KIRMIZI,
    )
    page.show_dialog(mesaj)
