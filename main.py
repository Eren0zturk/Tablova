import os

import flet as ft

from ekranlar.yan_menu import YanMenu
from ekranlar.yapi_ekrani import YapiEkrani
from renkler import KREM, YESIL
from veritabani import Veritabani

KLASOR = os.path.dirname(os.path.abspath(__file__))


def main(page):
    page.title = "Tablova"
    page.window.icon = os.path.join(KLASOR, "assets", "simge.ico")
    page.window.width = 1100
    page.window.height = 700
    page.theme = ft.Theme(color_scheme_seed=YESIL)
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = KREM
    page.padding = 0

    veritabani = Veritabani()
    yapi_ekrani = YapiEkrani()

    def dosya_degisti():
        if veritabani.tablolari_getir():
            yapi_ekrani.mesaj_goster("Sütunlarını görmek için soldan bir tablo seç.")
        else:
            yapi_ekrani.mesaj_goster("Bu veritabanında henüz tablo yok.")

    def tablo_secildi(tablo):
        yapi_ekrani.sutunlari_goster(tablo, veritabani.sutunlari_getir(tablo))

    yan_menu = YanMenu(page, veritabani, dosya_degisti, tablo_secildi)

    page.add(
        ft.Row(
            controls=[
                yan_menu.govde,
                ft.Container(content=yapi_ekrani.govde, padding=30, expand=True),
            ],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


if __name__ == "__main__":
    ft.run(main)
