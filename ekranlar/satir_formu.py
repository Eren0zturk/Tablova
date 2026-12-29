import re
import sqlite3

import flet as ft

from ekranlar.mesaj import bilgi_goster, hata_metni
from renkler import HATA, KIRMIZI

KUTU_YUKSEKLIGI = 84
YAZI_YUKSEKLIGI = 24
DIGER_YUKSEKLIK = 280
TAM_SAYI_TURLERI = ["INTEGER", "INT", "BIGINT", "SMALLINT", "TINYINT"]
ONDALIK_TURLERI = ["REAL", "FLOAT", "DOUBLE", "NUMERIC", "DECIMAL"]
TAM_SAYI = r"[+-]?[0-9]+"
ONDALIK_SAYI = r"[+-]?[0-9]+(\.[0-9]+)?"


def metne_cevir(deger):
    if deger is None:
        return ""
    if isinstance(deger, bytes):
        return f"BLOB ({len(deger)} bytes)"
    return str(deger)


def kural_yazisi(anahtar, zorunlu, varsayilan, otomatik, yeni):
    if yeni and anahtar and otomatik:
        return "Primary key. Leave empty to number it automatically."
    if yeni and varsayilan is not None:
        return f"Leave empty to use the default value: {varsayilan}."
    if anahtar and (zorunlu or otomatik):
        return "Primary key. Cannot be empty."
    if anahtar:
        return "Primary key."
    if zorunlu:
        return "Required. Cannot be empty."
    return "Optional."


def sayi_hatasi(tur, metin):
    tur = tur.upper().split("(")[0].strip()
    if tur in TAM_SAYI_TURLERI and not re.fullmatch(TAM_SAYI, metin):
        return "Enter a whole number, for example 12"
    if tur in ONDALIK_TURLERI and not re.fullmatch(ONDALIK_SAYI, metin):
        return "Enter a number, for example 12.5"
    return None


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
        self.turler = {}
        self.hata_yazisi = ft.Text(color=HATA)
        self.pencere = ft.AlertDialog()
        self.silme_penceresi = ft.AlertDialog()

    def yeni_satir(self, tablo_adi):
        self.formu_ac(
            tablo_adi,
            None,
            {},
            "New row",
            "Empty fields will be set to their default value or NULL.",
            [
                ft.TextButton("Cancel", on_click=self.vazgec_tiklandi),
                ft.Button("Add", on_click=self.ekle_tiklandi),
            ],
        )

    def satiri_duzenle(self, tablo_adi, kimlik, eski_degerler):
        self.formu_ac(
            tablo_adi,
            kimlik,
            eski_degerler,
            "Edit row",
            "Fields you clear will be set to NULL.",
            [
                ft.TextButton(
                    "Delete",
                    style=ft.ButtonStyle(color=HATA),
                    on_click=self.sil_tiklandi,
                ),
                ft.TextButton("Cancel", on_click=self.vazgec_tiklandi),
                ft.Button("Update", on_click=self.guncelle_tiklandi),
            ],
        )

    def formu_ac(self, tablo_adi, kimlik, eski_degerler, baslik, aciklama, dugmeler):
        if self.pencere.open:
            return
        self.tablo_adi = tablo_adi
        self.kimlik = kimlik
        self.eski_degerler = eski_degerler
        self.kutular = {}
        self.turler = {}
        yukseklik = DIGER_YUKSEKLIK
        baglar = self.veritabani.baglari_getir(tablo_adi)
        otomatik = self.veritabani.otomatik_numarali(tablo_adi)
        sutunlar = self.veritabani.yazilabilir_sutunlar(tablo_adi)
        for ad, tur, anahtar, zorunlu, varsayilan in sutunlar:
            deger = eski_degerler.get(ad)
            metin = metne_cevir(deger)
            kural = kural_yazisi(
                anahtar, zorunlu, varsayilan, otomatik, kimlik is None
            )
            if ad in baglar:
                kural += f" Must exist in the {baglar[ad]} table."
            self.turler[ad] = tur
            self.kutular[ad] = ft.TextField(
                label=f"{ad} ({tur})" if tur else ad,
                value=metin,
                helper=kural,
                multiline="\n" in metin,
                disabled=isinstance(deger, bytes),
            )
            yukseklik += KUTU_YUKSEKLIGI + metin.count("\n") * YAZI_YUKSEKLIGI
        self.hata_yazisi.value = ""
        sigmiyor = yukseklik > self.page.height
        alanlar = ft.Column(
            controls=[ft.Container(height=1), *self.kutular.values()],
            scroll=ft.ScrollMode.AUTO,
            spacing=16,
            expand=sigmiyor,
            tight=not sigmiyor,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self.pencere = ft.AlertDialog(
            modal=True,
            title=baslik,
            content=ft.Column(
                controls=[ft.Text(aciklama), self.hata_yazisi, alanlar],
                width=400,
                tight=not sigmiyor,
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
        if not self.sayilar_dogru(degerler):
            return
        try:
            self.veritabani.satir_ekle(self.tablo_adi, degerler)
        except sqlite3.Error as hata:
            self.hata_goster(f"Could not add row: {hata_metni(hata)}")
            return
        self.kapat(self.pencere)
        self.satir_eklendi()
        bilgi_goster(self.page, "Row added")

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
        if not self.sayilar_dogru(degerler):
            return
        try:
            self.veritabani.satir_guncelle(self.tablo_adi, self.kimlik, degerler)
        except sqlite3.Error as hata:
            self.hata_goster(f"Could not update row: {hata_metni(hata)}")
            return
        self.kapat(self.pencere)
        self.satir_degisti()
        bilgi_goster(self.page, "Row updated")

    def sayilar_dogru(self, degerler):
        dogru = True
        for ad, kutu in self.kutular.items():
            kutu.error = None
            if degerler.get(ad):
                kutu.error = sayi_hatasi(self.turler[ad], degerler[ad])
            if kutu.error:
                dogru = False
        self.hata_goster("" if dogru else "Correct the fields marked in red.")
        return dogru

    def sil_tiklandi(self, e):
        if self.silme_penceresi.open:
            return
        self.silme_penceresi = ft.AlertDialog(
            modal=True,
            title="Delete row?",
            content=ft.Text(f"This row will be deleted from the {self.tablo_adi} table."),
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
            self.veritabani.satir_sil(self.tablo_adi, self.kimlik)
        except sqlite3.Error as hata:
            self.hata_goster(f"Could not delete row: {hata_metni(hata)}")
            return
        self.kapat(self.pencere)
        self.satir_degisti()
        bilgi_goster(self.page, "Row deleted")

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
