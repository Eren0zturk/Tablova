import sqlite3

import flet as ft

from ekranlar.tablo import hucre_yaz, tablo_olustur
from renkler import KIRMIZI, YESIL
from veritabani import SONUC_SINIRI


class SqlEkrani:
    def __init__(self, page, veritabani, sql_calisti):
        self.page = page
        self.veritabani = veritabani
        self.sql_calisti = sql_calisti
        self.sql_kutusu = ft.TextField(
            label="SQL komutu",
            hint_text="SELECT * FROM tablo_adi;",
            multiline=True,
            min_lines=5,
            max_lines=5,
        )
        self.mesaj = ft.Text(selectable=True, expand=True)
        self.sonuc_yeri = ft.Container(expand=True)
        self.govde = ft.Column(
            controls=[
                self.sql_kutusu,
                ft.Row(
                    controls=[
                        ft.Button(
                            "Çalıştır",
                            icon=ft.Icons.PLAY_ARROW,
                            on_click=self.calistir_tiklandi,
                        ),
                        self.mesaj,
                    ]
                ),
                self.sonuc_yeri,
            ],
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            visible=False,
        )

    def sonucu_temizle(self):
        self.mesaj.value = ""
        self.sonuc_yeri.content = None

    def mesaji_yaz(self, metin, renk):
        self.mesaj.value = metin
        self.mesaj.color = renk

    def calistir_tiklandi(self, e):
        self.sonucu_temizle()
        sql = self.sql_kutusu.value.strip()
        if not sql:
            self.mesaji_yaz("Enter an SQL command.", KIRMIZI)
            self.page.update()
            return
        try:
            basliklar, satirlar, etkilenen = self.veritabani.sql_calistir(sql)
        except sqlite3.Error as hata:
            self.mesaji_yaz(f"Could not run SQL: {hata}", KIRMIZI)
            self.page.update()
            return
        if basliklar:
            self.sonucu_goster(basliklar, satirlar)
        else:
            self.mesaji_yaz(f"Çalıştırıldı. {etkilenen} satır etkilendi.", YESIL)
        self.sql_calisti()
        self.page.update()

    def sonucu_goster(self, basliklar, satirlar):
        if len(satirlar) > SONUC_SINIRI:
            satirlar = satirlar[:SONUC_SINIRI]
            self.mesaji_yaz(f"İlk {SONUC_SINIRI} satır gösteriliyor.", YESIL)
        else:
            self.mesaji_yaz(f"{len(satirlar)} satır bulundu.", YESIL)
        self.sonuc_yeri.content = tablo_olustur(
            basliklar,
            [[hucre_yaz(deger) for deger in satir] for satir in satirlar],
        )
