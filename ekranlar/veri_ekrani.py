import sqlite3

import flet as ft

from ekranlar.mesaj import hata_goster
from ekranlar.satir_formu import SatirFormu
from ekranlar.tablo import tablo_olustur
from veritabani import SAYFA_BOYU

EN_UZUN_YAZI = 100


def hucre_yaz(deger):
    if deger is None:
        return ft.Text("NULL", italic=True, color="grey")
    if isinstance(deger, bytes):
        return ft.Text(f"BLOB ({len(deger)} bayt)", italic=True, color="grey")
    metin = str(deger).replace("\n", " ")
    if len(metin) > EN_UZUN_YAZI:
        metin = metin[:EN_UZUN_YAZI] + "..."
    return ft.Text(metin)


class VeriEkrani:
    def __init__(self, page, veritabani):
        self.page = page
        self.veritabani = veritabani
        self.tablo_adi = None
        self.aranan = ""
        self.sayfa = 0
        self.sutun_adlari = []
        self.satirlar = []
        self.satir_formu = SatirFormu(
            page, veritabani, self.satir_eklendi, self.satir_degisti
        )
        self.arama_kutusu = ft.TextField(
            label="Tabloda ara",
            expand=True,
            on_submit=self.ara_tiklandi,
        )
        self.tablo_yeri = ft.Container(expand=True)
        self.sayfa_bilgisi = ft.Text()
        self.onceki_dugmesi = ft.TextButton(
            "Önceki",
            icon=ft.Icons.CHEVRON_LEFT,
            on_click=self.onceki_tiklandi,
        )
        self.sonraki_dugmesi = ft.TextButton(
            "Sonraki",
            icon=ft.Icons.CHEVRON_RIGHT,
            on_click=self.sonraki_tiklandi,
        )
        self.govde = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        self.arama_kutusu,
                        ft.Button("Ara", on_click=self.ara_tiklandi),
                        ft.TextButton("Temizle", on_click=self.temizle_tiklandi),
                        ft.Button(
                            "Satır ekle",
                            icon=ft.Icons.ADD,
                            on_click=self.satir_ekle_tiklandi,
                        ),
                    ]
                ),
                self.tablo_yeri,
                ft.Row(
                    controls=[
                        ft.Text("Düzenlemek veya silmek için satıra tıkla.", color="grey"),
                        self.onceki_dugmesi,
                        self.sayfa_bilgisi,
                        self.sonraki_dugmesi,
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            expand=True,
        )

    def tablo_goster(self, tablo_adi):
        self.arama_kutusu.value = ""
        self.sayfayi_goster(tablo_adi, "", 0)

    def sayfayi_goster(self, tablo_adi, aranan, sayfa, sona_kaydir=False):
        sutunlar = self.veritabani.sutunlari_getir(tablo_adi)
        toplam = self.veritabani.satir_sayisi(tablo_adi, aranan)
        son_sayfa = max(toplam - 1, 0) // SAYFA_BOYU
        sayfa = min(sayfa, son_sayfa)
        satirlar = self.veritabani.satirlari_getir(tablo_adi, aranan, sayfa)
        self.tablo_adi = tablo_adi
        self.aranan = aranan
        self.sayfa = sayfa
        self.sutun_adlari = [sutun[0] for sutun in sutunlar]
        self.satirlar = satirlar
        self.tablo_yeri.content = tablo_olustur(
            self.sutun_adlari,
            [[hucre_yaz(deger) for deger in satir] for kimlik, satir in satirlar],
            sona_kaydir,
            self.satira_tiklandi,
        )
        ilk = sayfa * SAYFA_BOYU + 1
        son = sayfa * SAYFA_BOYU + len(satirlar)
        if satirlar:
            self.sayfa_bilgisi.value = f"{ilk} - {son} / {toplam} satır"
        else:
            self.sayfa_bilgisi.value = "Satır bulunamadı"
        self.onceki_dugmesi.disabled = sayfa == 0
        self.sonraki_dugmesi.disabled = son >= toplam

    def sayfayi_degistir(self, aranan, sayfa, sona_kaydir=False):
        try:
            self.sayfayi_goster(self.tablo_adi, aranan, sayfa, sona_kaydir)
        except sqlite3.Error as hata:
            hata_goster(self.page, f"Could not read data: {hata}")
            return
        self.page.update()

    def ara_tiklandi(self, e):
        self.sayfayi_degistir(self.arama_kutusu.value.strip(), 0)

    def temizle_tiklandi(self, e):
        self.arama_kutusu.value = ""
        self.sayfayi_degistir("", 0)

    def satir_ekle_tiklandi(self, e):
        self.satir_formu.yeni_satir(self.tablo_adi)

    def satira_tiklandi(self, e):
        kimlik, satir = self.satirlar[e.control.data]
        eski_degerler = dict(zip(self.sutun_adlari, satir))
        self.satir_formu.satiri_duzenle(self.tablo_adi, kimlik, eski_degerler)

    def satir_degisti(self):
        self.sayfayi_degistir(self.aranan, self.sayfa)

    def satir_eklendi(self):
        self.arama_kutusu.value = ""
        toplam = self.veritabani.satir_sayisi(self.tablo_adi, "")
        self.sayfayi_degistir("", toplam // SAYFA_BOYU, sona_kaydir=True)

    def onceki_tiklandi(self, e):
        self.sayfayi_degistir(self.aranan, self.sayfa - 1)

    def sonraki_tiklandi(self, e):
        self.sayfayi_degistir(self.aranan, self.sayfa + 1)
