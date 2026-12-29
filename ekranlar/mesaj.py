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


def hata_metni(hata):
    if str(hata) == "FOREIGN KEY constraint failed":
        return "it would break a link between tables (FOREIGN KEY constraint failed)"
    return str(hata)
