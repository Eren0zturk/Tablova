import os
import sqlite3

import flet as ft

from renkler import KIRMIZI, KREM, YESIL

UZANTILAR = ["db", "sqlite", "sqlite3", "db3"]


class YanMenu:
    def __init__(self, page, veritabani, dosya_degisti):
        self.page = page
        self.veritabani = veritabani
        self.dosya_degisti = dosya_degisti
        self.dosya_secici = ft.FilePicker()
        self.dosya_adi = ft.Text("Açık dosya yok", color=KREM)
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
                    ft.Button(
                        "Dosya aç",
                        icon=ft.Icons.FOLDER_OPEN,
                        width=200,
                        bgcolor=KREM,
                        color=YESIL,
                        on_click=self.ac_tiklandi,
                    ),
                    ft.Button(
                        "Yeni oluştur",
                        icon=ft.Icons.ADD,
                        width=200,
                        bgcolor=KREM,
                        color=YESIL,
                        on_click=self.olustur_tiklandi,
                    ),
                    self.dosya_adi,
                ],
                spacing=15,
            ),
        )

    async def ac_tiklandi(self, e):
        dosyalar = await self.dosya_secici.pick_files(
            dialog_title="Veritabanı aç",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=UZANTILAR,
        )
        if dosyalar:
            self.dosyayi_yukle(self.veritabani.ac, dosyalar[0].path)

    async def olustur_tiklandi(self, e):
        yol = await self.dosya_secici.save_file(
            dialog_title="Yeni veritabanı oluştur",
            file_name="yeni.db",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=UZANTILAR,
        )
        if yol:
            self.dosyayi_yukle(self.veritabani.olustur, yol)

    def dosyayi_yukle(self, islem, yol):
        try:
            islem(yol)
        except (OSError, sqlite3.Error) as hata:
            self.hata_goster(hata)
            return
        self.dosya_adi.value = os.path.basename(yol)
        self.dosya_degisti()
        self.page.update()

    def hata_goster(self, hata):
        mesaj = ft.SnackBar(
            content=ft.Text(f"Dosya açılamadı: {hata}", color="white"),
            bgcolor=KIRMIZI,
        )
        self.page.show_dialog(mesaj)
