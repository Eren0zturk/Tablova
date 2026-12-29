import csv
import os
import sqlite3

import flet as ft

from csv_islemleri import csv_oku, csv_yaz, tur_bul
from ekranlar.mesaj import bilgi_goster, hata_goster
from ekranlar.yan_menu import YASAK_HARFLER
from json_islemleri import json_yaz

BICIMLER = {
    "csv_noktali": ("CSV, semicolon (Turkish Excel)", ".csv", ";"),
    "csv_virgul": ("CSV, comma", ".csv", ","),
    "tsv": ("TSV, tab", ".tsv", "\t"),
    "json": ("JSON", ".json", None),
}


class CsvEkrani:
    def __init__(self, page, veritabani, tablo_olusturuldu):
        self.page = page
        self.veritabani = veritabani
        self.tablo_olusturuldu = tablo_olusturuldu
        self.dosya_secici = ft.FilePicker()
        self.secim_acik = False
        self.basliklar = []
        self.satirlar = []
        self.klasor = None
        self.ad_kutusu = ft.TextField()
        self.bicim_kutusu = ft.Dropdown()
        self.pencere = ft.AlertDialog()

    async def ice_aktar_tiklandi(self, e):
        if self.secim_acik:
            return
        self.secim_acik = True
        try:
            dosyalar = await self.dosya_secici.pick_files(
                dialog_title="Select a CSV file",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["csv", "tsv", "txt"],
            )
        finally:
            self.secim_acik = False
        if dosyalar:
            self.dosyayi_oku(dosyalar[0].path)

    def dosyayi_oku(self, yol):
        try:
            self.basliklar, self.satirlar = csv_oku(yol)
        except (OSError, ValueError, csv.Error) as hata:
            hata_goster(self.page, f"Could not read CSV file: {hata}")
            return
        tablo = os.path.splitext(os.path.basename(yol))[0]
        self.ad_kutusu = ft.TextField(label="Table name", value=tablo, autofocus=True)
        aciklama = (
            f"Rows: {len(self.satirlar)}, columns: {len(self.basliklar)}. "
            "The first line of the file will be used as column names."
        )
        self.pencere_ac(
            "Import CSV",
            [ft.Text(aciklama), self.ad_kutusu],
            ft.Button("Import", on_click=self.ice_aktarma_onaylandi),
        )

    def ice_aktarma_onaylandi(self, e):
        if not self.pencere.open:
            return
        tablo = self.ad_kutusu.value.strip()
        if not tablo:
            self.ad_hatasi_goster("Enter a table name.")
            return
        sutunlar = []
        for sira, baslik in enumerate(self.basliklar):
            tur = tur_bul([satir[sira] for satir in self.satirlar])
            sutunlar.append((baslik, tur, False, False))
        try:
            self.veritabani.tabloyu_doldur(tablo, sutunlar, self.satirlar)
        except sqlite3.Error as hata:
            self.ad_hatasi_goster(f"Could not import: {hata}")
            return
        self.pencereyi_kapat()
        self.tablo_olusturuldu(tablo)
        bilgi_goster(self.page, f"Rows imported: {len(self.satirlar)}")

    async def disa_aktar(self, tablo):
        try:
            basliklar = [sutun[0] for sutun in self.veritabani.sutunlari_getir(tablo)]
            satirlar = self.veritabani.butun_satirlar(tablo)
        except sqlite3.Error as hata:
            hata_goster(self.page, f"Could not read table: {hata}")
            return
        await self.sonucu_aktar(tablo, basliklar, satirlar)

    async def sonucu_aktar(self, ad, basliklar, satirlar):
        if self.secim_acik:
            return
        self.secim_acik = True
        try:
            klasor = await self.dosya_secici.get_directory_path(
                dialog_title="Select a folder for the exported file"
            )
        finally:
            self.secim_acik = False
        if klasor:
            self.disa_aktarma_penceresi(ad, basliklar, satirlar, klasor)

    def disa_aktarma_penceresi(self, ad, basliklar, satirlar, klasor):
        self.basliklar = basliklar
        self.satirlar = satirlar
        self.klasor = klasor
        dosya_adi = ad
        for harf in YASAK_HARFLER:
            dosya_adi = dosya_adi.replace(harf, "_")
        self.ad_kutusu = ft.TextField(
            label="File name", value=dosya_adi, autofocus=True
        )
        secenekler = []
        for anahtar, (yazi, uzanti, ayrac) in BICIMLER.items():
            secenekler.append(ft.DropdownOption(key=anahtar, text=yazi))
        self.bicim_kutusu = ft.Dropdown(
            label="Format",
            value="csv_noktali",
            width=400,
            options=secenekler,
        )
        self.pencere_ac(
            "Export data",
            [
                ft.Text(f"Rows to export: {len(satirlar)}"),
                self.ad_kutusu,
                self.bicim_kutusu,
            ],
            ft.Button("Export", on_click=self.disa_aktarma_onaylandi),
        )

    def disa_aktarma_onaylandi(self, e):
        if not self.pencere.open:
            return
        ad = self.ad_kutusu.value.strip()
        if not ad or any(harf in YASAK_HARFLER for harf in ad):
            self.ad_hatasi_goster(f"Enter a valid name. Not allowed: {YASAK_HARFLER}")
            return
        yazi, uzanti, ayrac = BICIMLER[self.bicim_kutusu.value]
        if not ad.lower().endswith(uzanti):
            ad = ad + uzanti
        yol = os.path.join(self.klasor, ad)
        try:
            if uzanti == ".json":
                json_yaz(yol, self.basliklar, self.satirlar)
            else:
                csv_yaz(yol, self.basliklar, self.satirlar, ayrac)
        except FileExistsError:
            self.ad_hatasi_goster(
                "A file with this name already exists. Enter another name."
            )
            return
        except (OSError, ValueError) as hata:
            self.ad_hatasi_goster(f"Could not export: {hata}")
            return
        self.pencereyi_kapat()
        bilgi_goster(self.page, f"Rows exported to {ad}: {len(self.satirlar)}")

    def pencere_ac(self, baslik, alanlar, onay_dugmesi):
        self.pencere = ft.AlertDialog(
            modal=True,
            title=baslik,
            content=ft.Column(
                controls=alanlar,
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

    def ad_hatasi_goster(self, metin):
        self.ad_kutusu.error = metin
        self.page.update()
