import os
import sqlite3

import flet as ft

from renkler import KIRMIZI, KREM, YESIL

UZANTILAR = ["db", "sqlite", "sqlite3", "db3"]
YASAK_HARFLER = '\\/:*?"<>|'


class YanMenu:
    def __init__(self, page, veritabani, dosya_degisti, tablo_secildi):
        self.page = page
        self.veritabani = veritabani
        self.dosya_degisti = dosya_degisti
        self.tablo_secildi = tablo_secildi
        self.dosya_secici = ft.FilePicker()
        self.dosya_adi = ft.Text("Açık dosya yok", color=KREM)
        self.tablo_listesi = ft.ListView(expand=True, spacing=5)
        self.ac_dugmesi = ft.Button(
            "Dosya aç",
            icon=ft.Icons.FOLDER_OPEN,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            on_click=self.ac_tiklandi,
        )
        self.olustur_dugmesi = ft.Button(
            "Yeni oluştur",
            icon=ft.Icons.ADD,
            width=200,
            bgcolor=KREM,
            color=YESIL,
            on_click=self.olustur_tiklandi,
        )
        self.klasor = None
        self.ad_kutusu = ft.TextField(
            label="Dosya adı",
            autofocus=True,
            on_submit=self.ad_onaylandi,
        )
        self.ad_penceresi = ft.AlertDialog(
            modal=True,
            title="Yeni veritabanı",
            content=self.ad_kutusu,
            actions=[
                ft.TextButton("Vazgeç", on_click=self.vazgec_tiklandi),
                ft.Button("Oluştur", on_click=self.ad_onaylandi),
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
                            ),
                        ]
                    ),
                    self.ac_dugmesi,
                    self.olustur_dugmesi,
                    self.dosya_adi,
                    ft.Text("Tablolar", color=KREM, weight=ft.FontWeight.BOLD),
                    self.tablo_listesi,
                ],
                spacing=15,
            ),
        )

    def dugmeleri_ayarla(self, acik):
        self.ac_dugmesi.disabled = not acik
        self.olustur_dugmesi.disabled = not acik
        self.page.update()

    async def ac_tiklandi(self, e):
        self.dugmeleri_ayarla(False)
        try:
            dosyalar = await self.dosya_secici.pick_files(
                dialog_title="Veritabanı aç",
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
            self.hata_goster(f"Dosya açılamadı: {hata}")
            return
        self.ekrani_yenile()

    async def olustur_tiklandi(self, e):
        self.dugmeleri_ayarla(False)
        try:
            self.klasor = await self.dosya_secici.get_directory_path(
                dialog_title="Yeni veritabanının klasörünü seç"
            )
        finally:
            self.dugmeleri_ayarla(True)
        if self.klasor:
            self.ad_kutusu.value = "yeni.db"
            self.ad_kutusu.error = None
            self.page.show_dialog(self.ad_penceresi)

    def ad_onaylandi(self, e):
        ad = self.ad_kutusu.value.strip()
        if not ad or any(harf in YASAK_HARFLER for harf in ad):
            self.ad_hatasi_goster(f"Geçerli bir ad yaz. Kullanılamaz: {YASAK_HARFLER}")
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

    def tabloya_tiklandi(self, e):
        try:
            self.tablo_secildi(e.control.data)
        except sqlite3.Error as hata:
            self.hata_goster(f"Tablo okunamadı: {hata}")
            return
        for satir in self.tablo_listesi.controls:
            secili = satir.data == e.control.data
            satir.bgcolor = KREM if secili else None
            satir.content.color = YESIL if secili else KREM
        self.page.update()

    def hata_goster(self, metin):
        mesaj = ft.SnackBar(
            content=ft.Text(metin, color="white"),
            bgcolor=KIRMIZI,
        )
        self.page.show_dialog(mesaj)
