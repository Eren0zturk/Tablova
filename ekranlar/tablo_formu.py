import sqlite3

import flet as ft

from ekranlar.mesaj import bilgi_goster, hata_goster, hata_metni
from renkler import HATA, KIRMIZI

TURLER = ["INTEGER", "TEXT", "REAL", "NUMERIC", "BLOB"]
BAG_YOK = ""


class SutunSatiri:
    def __init__(self, ad, tur, anahtar, tablolar, sil_tiklandi):
        self.ad = ft.TextField(label="Column name", value=ad, expand=True)
        self.tur = ft.Dropdown(
            label="Type",
            value=tur,
            width=150,
            options=[ft.DropdownOption(key=secenek) for secenek in TURLER],
        )
        self.bag = ft.Dropdown(
            label="Linked table",
            value=BAG_YOK,
            width=190,
            options=[ft.DropdownOption(key=BAG_YOK, text="None")]
            + [ft.DropdownOption(key=tablo) for tablo in tablolar],
        )
        self.anahtar = ft.Checkbox(label="Key", value=anahtar)
        self.zorunlu = ft.Checkbox(label="Required", value=False)
        self.govde = ft.Row(
            controls=[
                self.ad,
                self.tur,
                self.bag,
                self.anahtar,
                self.zorunlu,
                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    tooltip="Remove column",
                    on_click=lambda e: sil_tiklandi(self),
                ),
            ]
        )


class TabloFormu:
    def __init__(self, page, veritabani, tablo_olusturuldu, tablo_silindi):
        self.page = page
        self.veritabani = veritabani
        self.tablo_olusturuldu = tablo_olusturuldu
        self.tablo_silindi = tablo_silindi
        self.silinecek_tablo = None
        self.sutunlar = []
        self.tablolar = []
        self.ad_kutusu = ft.TextField(label="Table name")
        self.hata_yazisi = ft.Text(color=HATA)
        self.alanlar = ft.Column()
        self.pencere = ft.AlertDialog()
        self.silme_penceresi = ft.AlertDialog()

    def yeni_tablo(self):
        if self.pencere.open:
            return
        self.tablolar = self.veritabani.baglanabilir_tablolar()
        self.sutunlar = [
            SutunSatiri("id", "INTEGER", True, self.tablolar, self.sutunu_cikar)
        ]
        self.ad_kutusu = ft.TextField(label="Table name", autofocus=True)
        self.hata_yazisi = ft.Text(color=HATA)
        self.alanlar = ft.Column(
            controls=[ft.Container(height=1), self.sutunlar[0].govde],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        self.pencere = ft.AlertDialog(
            modal=True,
            title="New table",
            content=ft.Column(
                controls=[
                    ft.Text(
                        "A key tells rows apart. "
                        "A required column cannot be left empty. "
                        "A linked column accepts only keys of the linked table."
                    ),
                    self.hata_yazisi,
                    self.ad_kutusu,
                    self.alanlar,
                    ft.TextButton(
                        "Add column",
                        icon=ft.Icons.ADD,
                        on_click=self.sutun_ekle_tiklandi,
                    ),
                ],
                width=850,
            ),
            actions=[
                ft.TextButton("Cancel", on_click=self.vazgec_tiklandi),
                ft.Button("Create", on_click=self.olustur_tiklandi),
            ],
        )
        self.page.show_dialog(self.pencere)

    async def sutun_ekle_tiklandi(self, e):
        sutun = SutunSatiri("", "TEXT", False, self.tablolar, self.sutunu_cikar)
        self.sutunlar.append(sutun)
        self.alanlar.controls.append(sutun.govde)
        self.page.update()
        await self.alanlar.scroll_to(offset=-1)
        await sutun.ad.focus()

    def sutunu_cikar(self, sutun):
        if sutun not in self.sutunlar:
            return
        self.sutunlar.remove(sutun)
        self.alanlar.controls.remove(sutun.govde)
        self.page.update()

    def olustur_tiklandi(self, e):
        if not self.pencere.open:
            return
        tablo = self.ad_kutusu.value.strip()
        sutunlar = []
        baglar = []
        for sutun in self.sutunlar:
            ad = sutun.ad.value.strip()
            sutunlar.append(
                (ad, sutun.tur.value, sutun.anahtar.value, sutun.zorunlu.value)
            )
            if sutun.bag.value != BAG_YOK:
                baglar.append((ad, sutun.bag.value))
        if not tablo:
            self.form_hatasi_goster("Enter a table name.")
            return
        if not sutunlar:
            self.form_hatasi_goster("Add at least one column.")
            return
        if any(not sutun[0] for sutun in sutunlar):
            self.form_hatasi_goster("Enter a name for every column.")
            return
        try:
            self.veritabani.tablo_olustur(tablo, sutunlar, baglar)
        except sqlite3.Error as hata:
            self.form_hatasi_goster(f"Could not create table: {hata}")
            return
        self.kapat(self.pencere)
        self.tablo_olusturuldu(tablo)
        bilgi_goster(self.page, "Table created")

    def silmeyi_sor(self, tablo):
        if self.silme_penceresi.open:
            return
        self.silinecek_tablo = tablo
        satir_sayisi = self.veritabani.satir_sayisi(tablo, "")
        self.silme_penceresi = ft.AlertDialog(
            modal=True,
            title="Delete table?",
            content=ft.Text(f"The {tablo} table will be deleted. Rows in it: {satir_sayisi}"),
            actions=[
                ft.TextButton("Cancel", on_click=self.silmeden_vazgecildi),
                ft.Button(
                    "Yes, delete",
                    bgcolor=KIRMIZI,
                    color="white",
                    on_click=self.silme_onaylandi,
                ),
            ],
        )
        self.page.show_dialog(self.silme_penceresi)

    def silme_onaylandi(self, e):
        if not self.silme_penceresi.open:
            return
        self.kapat(self.silme_penceresi)
        try:
            self.veritabani.tablo_sil(self.silinecek_tablo)
        except sqlite3.Error as hata:
            hata_goster(self.page, f"Could not delete table: {hata_metni(hata)}")
            return
        self.tablo_silindi()
        bilgi_goster(self.page, "Table deleted")

    def silmeden_vazgecildi(self, e):
        self.kapat(self.silme_penceresi)

    def vazgec_tiklandi(self, e):
        self.kapat(self.pencere)

    def kapat(self, pencere):
        pencere.open = False
        self.page.update()

    def form_hatasi_goster(self, metin):
        self.hata_yazisi.value = metin
        self.page.update()
