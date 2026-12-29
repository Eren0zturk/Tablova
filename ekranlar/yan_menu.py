import os
import sqlite3

import flet as ft

from ekranlar.mesaj import hata_goster
from renkler import KREM, YESIL

UZANTILAR = ["db", "sqlite", "sqlite3", "db3"]
YASAK_HARFLER = '\\/:*?"<>|'


class YanMenu:
    def __init__(
        self,
        page,
        veritabani,
        kayit,
        dosya_degisti,
        tablo_secildi,
        ozet_ac,
        yeni_tablo,
        sql_ac,
        csv_al,
    ):
        self.page = page
        self.veritabani = veritabani
        self.kayit = kayit
        self.dosya_degisti = dosya_degisti
        self.tablo_secildi = tablo_secildi
        self.ozet_ac = ozet_ac
        self.yeni_tablo = yeni_tablo
        self.sql_ac = sql_ac
        self.dosya_secici = ft.FilePicker()
        self.dosya_adi = ft.Text("No open file", color=KREM)
        self.tema_dugmesi = ft.IconButton(
            icon=ft.Icons.DARK_MODE,
            icon_color=KREM,
            tooltip="Dark theme",
            on_click=self.tema_degisti,
        )
        self.tablo_listesi = ft.ListView(expand=True, spacing=5)
        self.ac_dugmesi = ft.Button(
            "Open file",
            icon=ft.Icons.FOLDER_OPEN,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            on_click=self.ac_tiklandi,
        )
        self.olustur_dugmesi = ft.Button(
            "Create new",
            icon=ft.Icons.ADD,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            on_click=self.olustur_tiklandi,
        )
        self.ozet_dugmesi = ft.Button(
            "Dashboard",
            icon=ft.Icons.DASHBOARD,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            visible=False,
            on_click=self.ozet_tiklandi,
        )
        self.yeni_tablo_dugmesi = ft.TextButton(
            "New table",
            icon=ft.Icons.ADD,
            style=ft.ButtonStyle(color=KREM),
            visible=False,
            on_click=self.yeni_tablo_tiklandi,
        )
        self.sql_dugmesi = ft.Button(
            "Run SQL",
            icon=ft.Icons.CODE,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            visible=False,
            on_click=self.sql_tiklandi,
        )
        self.csv_dugmesi = ft.Button(
            "Import CSV",
            icon=ft.Icons.UPLOAD_FILE,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            visible=False,
            on_click=csv_al,
        )
        self.klasor = None
        self.ad_kutusu = ft.TextField(
            label="File name",
            autofocus=True,
            on_submit=self.ad_onaylandi,
        )
        self.ad_penceresi = ft.AlertDialog(
            modal=True,
            title="New database",
            content=self.ad_kutusu,
            actions=[
                ft.TextButton("Cancel", on_click=self.vazgec_tiklandi),
                ft.Button("Create", on_click=self.ad_onaylandi),
            ],
        )
        self.govde = ft.Container(
            width=240,
            bgcolor=YESIL,
            padding=20,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Image(src="simge.png", width=40, height=40),
                            ft.Text(
                                "Tablova",
                                size=26,
                                weight=ft.FontWeight.BOLD,
                                color=KREM,
                                expand=True,
                            ),
                            self.tema_dugmesi,
                        ]
                    ),
                    self.ac_dugmesi,
                    self.olustur_dugmesi,
                    self.dosya_adi,
                    kayit.govde,
                    self.ozet_dugmesi,
                    ft.Row(
                        controls=[
                            ft.Text("Tables", color=KREM, weight=ft.FontWeight.BOLD),
                            self.yeni_tablo_dugmesi,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    self.tablo_listesi,
                    self.sql_dugmesi,
                    self.csv_dugmesi,
                ],
                spacing=15,
            ),
        )

    def tema_degisti(self, e):
        if self.page.theme_mode == ft.ThemeMode.LIGHT:
            self.page.theme_mode = ft.ThemeMode.DARK
            self.tema_dugmesi.icon = ft.Icons.LIGHT_MODE
            self.tema_dugmesi.tooltip = "Light theme"
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT
            self.tema_dugmesi.icon = ft.Icons.DARK_MODE
            self.tema_dugmesi.tooltip = "Dark theme"
        self.page.update()

    def dugmeleri_ayarla(self, acik):
        self.ac_dugmesi.disabled = not acik
        self.olustur_dugmesi.disabled = not acik
        self.page.update()

    async def ac_tiklandi(self, e):
        await self.kayit.kaydetmeyi_sor(self.dosya_sec)

    async def dosya_sec(self):
        self.dugmeleri_ayarla(False)
        try:
            dosyalar = await self.dosya_secici.pick_files(
                dialog_title="Open database",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=UZANTILAR,
            )
        finally:
            self.dugmeleri_ayarla(True)
        if dosyalar:
            self.dosyayi_ac(dosyalar[0].path)

    def dosyayi_ac(self, yol):
        try:
            self.veritabani.ac(yol)
        except (OSError, sqlite3.Error) as hata:
            hata_goster(self.page, f"Could not open file: {hata}")
            return
        self.ekrani_yenile()

    async def olustur_tiklandi(self, e):
        await self.kayit.kaydetmeyi_sor(self.klasor_sec)

    async def klasor_sec(self):
        self.dugmeleri_ayarla(False)
        try:
            self.klasor = await self.dosya_secici.get_directory_path(
                dialog_title="Select a folder for the new database"
            )
        finally:
            self.dugmeleri_ayarla(True)
        if self.klasor:
            self.ad_kutusu.value = "new.db"
            self.ad_kutusu.error = None
            self.page.show_dialog(self.ad_penceresi)

    def ad_onaylandi(self, e):
        ad = self.ad_kutusu.value.strip()
        if not ad or any(harf in YASAK_HARFLER for harf in ad):
            self.ad_hatasi_goster(f"Enter a valid name. Not allowed: {YASAK_HARFLER}")
            return
        if not ad.lower().endswith(tuple("." + uzanti for uzanti in UZANTILAR)):
            ad = ad + ".db"
        try:
            self.veritabani.olustur(os.path.join(self.klasor, ad))
        except (OSError, sqlite3.Error) as hata:
            self.ad_hatasi_goster(str(hata))
            return
        self.page.pop_dialog()
        self.ekrani_yenile()

    def ad_hatasi_goster(self, metin):
        self.ad_kutusu.error = metin
        self.page.update()

    def vazgec_tiklandi(self, e):
        self.page.pop_dialog()

    def ekrani_yenile(self):
        self.dosya_adi.value = os.path.basename(self.veritabani.yol)
        self.ozet_dugmesi.visible = True
        self.yeni_tablo_dugmesi.visible = True
        self.sql_dugmesi.visible = True
        self.csv_dugmesi.visible = True
        self.tablolari_goster()
        self.dosya_degisti()
        self.page.update()

    def tablolari_goster(self):
        self.tablo_listesi.controls = []
        for tablo in self.veritabani.tablolari_getir():
            self.tablo_listesi.controls.append(
                ft.Container(
                    content=ft.Text(tablo, color=KREM),
                    data=tablo,
                    padding=10,
                    border_radius=8,
                    on_click=self.tabloya_tiklandi,
                )
            )

    def ozet_tiklandi(self, e):
        self.ozet_ac()
        self.secimi_goster(None)
        self.page.update()

    def yeni_tablo_tiklandi(self, e):
        self.yeni_tablo()

    def sql_tiklandi(self, e):
        self.sql_ac()
        self.secimi_goster(None)
        self.page.update()

    def tabloya_tiklandi(self, e):
        self.tabloyu_sec(e.control.data)

    def tabloyu_sec(self, tablo):
        try:
            self.tablo_secildi(tablo)
        except sqlite3.Error as hata:
            hata_goster(self.page, f"Could not read table: {hata}")
            return
        self.secimi_goster(tablo)
        self.page.update()

    def secimi_goster(self, tablo):
        for satir in self.tablo_listesi.controls:
            secili = satir.data == tablo
            satir.bgcolor = KREM if secili else None
            satir.content.color = YESIL if secili else KREM
