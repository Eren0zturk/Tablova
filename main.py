import os

import flet as ft

from ekranlar.veri_ekrani import VeriEkrani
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
    veri_ekrani = VeriEkrani(page, veritabani)
    yapi_ekrani = YapiEkrani()
    baslik = ft.Text(
        "Başlamak için bir veritabanı aç veya yeni oluştur.",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=YESIL,
    )
    yapi_ekrani.govde.visible = False

    def sekme_degisti(e):
        veri_ekrani.govde.visible = sekmeler.selected_index == 0
        yapi_ekrani.govde.visible = sekmeler.selected_index == 1
        page.update()

    sekmeler = ft.Tabs(
        length=2,
        on_change=sekme_degisti,
        expand=True,
        visible=False,
        content=ft.Column(
            controls=[
                ft.TabBar(tabs=[ft.Tab(label="Veriler"), ft.Tab(label="Yapı")]),
                veri_ekrani.govde,
                yapi_ekrani.govde,
            ],
        ),
    )

    def dosya_degisti():
        sekmeler.visible = False
        if veritabani.tablolari_getir():
            baslik.value = "Verilerini görmek için soldan bir tablo seç."
        else:
            baslik.value = "Bu veritabanında henüz tablo yok."

    def tablo_secildi(tablo):
        veri_ekrani.tablo_goster(tablo)
        yapi_ekrani.sutunlari_goster(veritabani.sutunlari_getir(tablo))
        baslik.value = tablo
        sekmeler.visible = True

    yan_menu = YanMenu(page, veritabani, dosya_degisti, tablo_secildi)

    page.add(
        ft.Row(
            controls=[
                yan_menu.govde,
                ft.Container(
                    content=ft.Column(controls=[baslik, sekmeler]),
                    padding=30,
                    expand=True,
                ),
            ],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


if __name__ == "__main__":
    ft.run(main)
