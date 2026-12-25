import flet as ft

from ekranlar.tablo import tablo_olustur


class YapiEkrani:
    def __init__(self):
        self.govde = ft.Container(expand=True)

    def sutunlari_goster(self, sutunlar):
        satirlar = []
        for ad, tur, anahtar in sutunlar:
            satirlar.append(
                [
                    ft.Text(ad),
                    ft.Text(tur or "Belirtilmemiş"),
                    ft.Text("Evet" if anahtar else ""),
                ]
            )
        self.govde.content = tablo_olustur(
            ["Sütun adı", "Türü", "Birincil anahtar"], satirlar
        )
