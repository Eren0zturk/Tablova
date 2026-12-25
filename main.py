import os

import flet as ft

from ekranlar.yan_menu import YanMenu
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
    bilgi = ft.Text(
        "Başlamak için bir veritabanı aç veya yeni oluştur.",
        size=18,
        color=YESIL,
    )

    def dosya_degisti():
        bilgi.value = f"Açık dosya: {veritabani.yol}"

    yan_menu = YanMenu(page, veritabani, dosya_degisti)

    page.add(
        ft.Row(
            controls=[
                yan_menu.govde,
                ft.Container(content=bilgi, padding=30, expand=True),
            ],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


if __name__ == "__main__":
    ft.run(main)
