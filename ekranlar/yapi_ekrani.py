import flet as ft

from renkler import KREM, YESIL


class YapiEkrani:
    def __init__(self):
        self.baslik = ft.Text(size=22, weight=ft.FontWeight.BOLD, color=YESIL)
        self.tablo = ft.DataTable(
            columns=[
                ft.DataColumn(label=ft.Text("Sütun adı")),
                ft.DataColumn(label=ft.Text("Türü")),
                ft.DataColumn(label=ft.Text("Birincil anahtar")),
            ],
            rows=[],
            heading_row_color=YESIL,
            heading_text_style=ft.TextStyle(color=KREM, weight=ft.FontWeight.BOLD),
        )
        self.govde = ft.Column(
            controls=[
                self.baslik,
                ft.Row(controls=[self.tablo], scroll=ft.ScrollMode.AUTO),
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        self.mesaj_goster("Başlamak için bir veritabanı aç veya yeni oluştur.")

    def mesaj_goster(self, mesaj):
        self.baslik.value = mesaj
        self.tablo.visible = False

    def sutunlari_goster(self, tablo_adi, sutunlar):
        self.baslik.value = tablo_adi
        self.tablo.rows = []
        for ad, tur, anahtar in sutunlar:
            self.tablo.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(ad)),
                        ft.DataCell(ft.Text(tur or "Belirtilmemiş")),
                        ft.DataCell(ft.Text("Evet" if anahtar else "")),
                    ]
                )
            )
        self.tablo.visible = True
