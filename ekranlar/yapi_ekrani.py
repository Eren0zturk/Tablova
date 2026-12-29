import flet as ft

from ekranlar.tablo import tablo_olustur


class YapiEkrani:
    def __init__(self, veritabani, yapi_formu):
        self.veritabani = veritabani
        self.yapi_formu = yapi_formu
        self.tablo = None
        self.sutun_yeri = ft.Container(expand=True)
        self.govde = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Button(
                            "Add column",
                            icon=ft.Icons.ADD,
                            on_click=self.sutun_ekle_tiklandi,
                        ),
                        ft.Button(
                            "Rename table",
                            icon=ft.Icons.EDIT,
                            on_click=self.ad_degistir_tiklandi,
                        ),
                    ]
                ),
                self.sutun_yeri,
            ],
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            visible=False,
        )

    def tablo_goster(self, tablo):
        self.tablo = tablo
        satirlar = []
        baglar = self.veritabani.baglari_getir(tablo)
        for bilgi in self.veritabani.sutun_bilgileri(tablo):
            ad, tur, anahtar, zorunlu, varsayilan = bilgi
            satirlar.append(
                [
                    ft.Text(ad),
                    ft.Text(tur or "Not specified"),
                    ft.Text("Yes" if anahtar else ""),
                    ft.Text("Yes" if zorunlu else ""),
                    ft.Text(varsayilan or ""),
                    ft.Text(baglar.get(ad, "")),
                ]
            )
        self.sutun_yeri.content = tablo_olustur(
            ["Column name", "Type", "Key", "Required", "Default", "Linked table"],
            satirlar,
        )

    def sutun_ekle_tiklandi(self, e):
        self.yapi_formu.yeni_sutun(self.tablo)

    def ad_degistir_tiklandi(self, e):
        self.yapi_formu.yeni_ad(self.tablo)
