import sqlite3

import flet as ft

from ekranlar.mesaj import bilgi_goster
from ekranlar.tablo_formu import TURLER
from renkler import HATA


class YapiFormu:
    def __init__(self, page, veritabani, tablo_degisti):
        self.page = page
        self.veritabani = veritabani
        self.tablo_degisti = tablo_degisti
        self.tablo = None
        self.ad_kutusu = ft.TextField()
        self.tur_kutusu = ft.Dropdown()
        self.varsayilan_kutusu = ft.TextField()
        self.zorunlu_kutusu = ft.Checkbox()
        self.hata_yazisi = ft.Text(color=HATA)
        self.pencere = ft.AlertDialog()

    def yeni_sutun(self, tablo):
        if self.pencere.open:
            return
        self.tablo = tablo
        self.ad_kutusu = ft.TextField(label="Column name", autofocus=True)
        self.tur_kutusu = ft.Dropdown(
            label="Type",
            value="TEXT",
            width=400,
            options=[ft.DropdownOption(key=tur) for tur in TURLER],
        )
        self.varsayilan_kutusu = ft.TextField(
            label="Default value",
            helper="Existing rows will get this value. Leave empty for NULL.",
        )
        self.zorunlu_kutusu = ft.Checkbox(label="Required", value=False)
        self.pencere_ac(
            "Add column",
            [
                self.ad_kutusu,
                self.tur_kutusu,
                self.varsayilan_kutusu,
                self.zorunlu_kutusu,
            ],
            ft.Button("Add", on_click=self.sutun_onaylandi),
        )

    def sutun_onaylandi(self, e):
        if not self.pencere.open:
            return
        ad = self.ad_kutusu.value.strip()
        varsayilan = self.varsayilan_kutusu.value.strip()
        zorunlu = self.zorunlu_kutusu.value
        if not ad:
            self.hatayi_goster("Enter a column name.")
            return
        if zorunlu and not varsayilan:
            self.hatayi_goster("A required column needs a default value.")
            return
        try:
            self.veritabani.sutun_ekle(
                self.tablo, ad, self.tur_kutusu.value, zorunlu, varsayilan
            )
        except sqlite3.Error as hata:
            self.hatayi_goster(f"Could not add column: {hata}")
            return
        self.pencereyi_kapat()
        self.tablo_degisti(self.tablo)
        bilgi_goster(self.page, "Column added")

    def yeni_ad(self, tablo):
        if self.pencere.open:
            return
        self.tablo = tablo
        self.ad_kutusu = ft.TextField(
            label="New table name",
            value=tablo,
            autofocus=True,
            on_submit=self.ad_onaylandi,
        )
        self.pencere_ac(
            "Rename table",
            [self.ad_kutusu],
            ft.Button("Rename", on_click=self.ad_onaylandi),
        )

    def ad_onaylandi(self, e):
        if not self.pencere.open:
            return
        ad = self.ad_kutusu.value.strip()
        if not ad:
            self.hatayi_goster("Enter a table name.")
            return
        if ad == self.tablo:
            self.pencereyi_kapat()
            return
        try:
            self.veritabani.tablo_adini_degistir(self.tablo, ad)
        except sqlite3.Error as hata:
            self.hatayi_goster(f"Could not rename table: {hata}")
            return
        self.pencereyi_kapat()
        self.tablo_degisti(ad)
        bilgi_goster(self.page, "Table renamed")

    def pencere_ac(self, baslik, alanlar, onay_dugmesi):
        self.hata_yazisi = ft.Text(color=HATA, visible=False)
        self.pencere = ft.AlertDialog(
            modal=True,
            title=baslik,
            content=ft.Column(
                controls=[*alanlar, self.hata_yazisi],
                width=400,
                tight=True,
                spacing=20,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=self.vazgec_tiklandi),
                onay_dugmesi,
            ],
        )
        self.page.show_dialog(self.pencere)

    def pencereyi_kapat(self):
        self.pencere.open = False
        self.page.update()

    def vazgec_tiklandi(self, e):
        self.pencereyi_kapat()

    def hatayi_goster(self, metin):
        self.hata_yazisi.value = metin
        self.hata_yazisi.visible = True
        self.page.update()
