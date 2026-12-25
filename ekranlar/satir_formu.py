import sqlite3

import flet as ft

from ekranlar.mesaj import bilgi_goster
from renkler import KIRMIZI


def metne_cevir(deger):
    if deger is None:
        return ""
    if isinstance(deger, bytes):
        return f"BLOB ({len(deger)} bayt)"
    return str(deger)


class SatirFormu:
    def __init__(self, page, veritabani, satir_eklendi, satir_degisti):
        self.page = page
        self.veritabani = veritabani
        self.satir_eklendi = satir_eklendi
        self.satir_degisti = satir_degisti
        self.tablo_adi = None
        self.kimlik = None
        self.eski_degerler = {}
        self.kutular = {}
        self.hata_yazisi = ft.Text(color=KIRMIZI)
        self.pencere = ft.AlertDialog()
        self.silme_penceresi = ft.AlertDialog()

    def yeni_satir(self, tablo_adi):
        self.formu_ac(
            tablo_adi,
            None,
            {},
            "Yeni satır",
            "Boş bıraktığın alanlara varsayılan değer veya NULL yazılır.",
            [
                ft.TextButton("Vazgeç", on_click=self.vazgec_tiklandi),
                ft.Button("Ekle", on_click=self.ekle_tiklandi),
            ],
        )

    def satiri_duzenle(self, tablo_adi, kimlik, eski_degerler):
        self.formu_ac(
            tablo_adi,
            kimlik,
            eski_degerler,
            "Satırı düzenle",
            "İçini sildiğin alanlara NULL yazılır.",
            [
                ft.TextButton(
                    "Sil",
                    style=ft.ButtonStyle(color=KIRMIZI),
                    on_click=self.sil_tiklandi,
                ),
                ft.TextButton("Vazgeç", on_click=self.vazgec_tiklandi),
                ft.Button("Güncelle", on_click=self.guncelle_tiklandi),
            ],
        )

    def formu_ac(self, tablo_adi, kimlik, eski_degerler, baslik, aciklama, dugmeler):
        if self.pencere.open:
            return
        self.tablo_adi = tablo_adi
        self.kimlik = kimlik
        self.eski_degerler = eski_degerler
        self.kutular = {}
        for ad, tur in self.veritabani.yazilabilir_sutunlar(tablo_adi):
            deger = eski_degerler.get(ad)
            metin = metne_cevir(deger)
            self.kutular[ad] = ft.TextField(
                label=f"{ad} ({tur})" if tur else ad,
                value=metin,
                multiline="\n" in metin,
                disabled=isinstance(deger, bytes),
            )
        self.hata_yazisi.value = ""
        alanlar = ft.Column(
            controls=[ft.Container(height=1), *self.kutular.values()],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self.pencere = ft.AlertDialog(
            modal=True,
            title=baslik,
            content=ft.Column(
                controls=[ft.Text(aciklama), self.hata_yazisi, alanlar],
                width=400,
            ),
            actions=dugmeler,
        )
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
            self.hata_goster(f"Could not add row: {hata}")
            return
        self.kapat(self.pencere)
        self.satir_eklendi()
        bilgi_goster(self.page, "Satır eklendi")

    def guncelle_tiklandi(self, e):
        if not self.pencere.open:
            return
        degerler = {}
        for ad, kutu in self.kutular.items():
            if kutu.value != metne_cevir(self.eski_degerler[ad]):
                degerler[ad] = kutu.value or None
        if not degerler:
            self.kapat(self.pencere)
            return
        try:
            self.veritabani.satir_guncelle(self.tablo_adi, self.kimlik, degerler)
        except sqlite3.Error as hata:
            self.hata_goster(f"Could not update row: {hata}")
            return
        self.kapat(self.pencere)
        self.satir_degisti()
        bilgi_goster(self.page, "Satır güncellendi")

    def sil_tiklandi(self, e):
        if self.silme_penceresi.open:
            return
        self.silme_penceresi = ft.AlertDialog(
            modal=True,
            title="Satır silinsin mi?",
            content=ft.Text(f"{self.tablo_adi} tablosundan bu satır silinecek."),
            actions=[
                ft.TextButton("Vazgeç", on_click=self.silmeden_vazgecildi),
                ft.Button(
                    "Evet, sil",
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
            self.veritabani.satir_sil(self.tablo_adi, self.kimlik)
        except sqlite3.Error as hata:
            self.hata_goster(f"Could not delete row: {hata}")
            return
        self.kapat(self.pencere)
        self.satir_degisti()
        bilgi_goster(self.page, "Satır silindi")

    def silmeden_vazgecildi(self, e):
        self.kapat(self.silme_penceresi)

    def vazgec_tiklandi(self, e):
        self.kapat(self.pencere)

    def kapat(self, pencere):
        pencere.open = False
        self.page.update()

    def hata_goster(self, metin):
        self.hata_yazisi.value = metin
        self.page.update()
