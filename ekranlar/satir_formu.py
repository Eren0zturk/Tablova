import sqlite3

import flet as ft

from ekranlar.mesaj import bilgi_goster
from renkler import KIRMIZI


class SatirFormu:
    def __init__(self, page, veritabani, satir_eklendi):
        self.page = page
        self.veritabani = veritabani
        self.satir_eklendi = satir_eklendi
        self.tablo_adi = None
        self.kutular = {}
        self.hata_yazisi = ft.Text(color=KIRMIZI)
        self.alanlar = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self.pencere = ft.AlertDialog(
            modal=True,
            title="Yeni satır",
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Boş bıraktığın alanlara varsayılan değer veya NULL yazılır."
                    ),
                    self.hata_yazisi,
                    self.alanlar,
                ],
                width=400,
            ),
            actions=[
                ft.TextButton("Vazgeç", on_click=self.vazgec_tiklandi),
                ft.Button("Ekle", on_click=self.ekle_tiklandi),
            ],
        )

    def ac(self, tablo_adi):
        self.tablo_adi = tablo_adi
        self.kutular = {}
        for ad, tur in self.veritabani.yazilabilir_sutunlar(tablo_adi):
            etiket = f"{ad} ({tur})" if tur else ad
            self.kutular[ad] = ft.TextField(label=etiket)
        self.hata_yazisi.value = ""
        self.alanlar.controls = list(self.kutular.values())
        self.page.show_dialog(self.pencere)

    def ekle_tiklandi(self, e):
        if not self.pencere.open:
            return
        degerler = {}
        for ad, kutu in self.kutular.items():
            if kutu.value:
                degerler[ad] = kutu.value
        try:
            self.veritabani.satir_ekle(self.tablo_adi, degerler)
        except sqlite3.Error as hata:
            self.hata_yazisi.value = f"Could not add row: {hata}"
            self.page.update()
            return
        self.page.pop_dialog()
        self.satir_eklendi()
        bilgi_goster(self.page, "Satır eklendi")

    def vazgec_tiklandi(self, e):
        self.page.pop_dialog()
