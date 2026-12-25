import flet as ft

from renkler import KIRMIZI, YESIL


def mesaj_goster(page, metin, renk):
    mesaj = ft.SnackBar(
        content=ft.Text(metin, color="white"),
        bgcolor=renk,
    )
    page.show_dialog(mesaj)


def hata_goster(page, metin):
    mesaj_goster(page, metin, KIRMIZI)


def bilgi_goster(page, metin):
    mesaj_goster(page, metin, YESIL)
