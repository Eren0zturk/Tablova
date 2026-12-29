import sqlite3
import time

import flet as ft

from ekranlar.tablo import hucre_yaz, tablo_olustur
from renkler import HATA, SOLUK, VURGU
from veritabani import OKUMA_SINIRI, SONUC_SINIRI

GECMIS_BOYU = 10
SABLONLAR = {
    "SELECT: choose and filter rows": (
        "SELECT *\nFROM table_name\nWHERE column_name = 'value'\nORDER BY column_name;"
    ),
    "GROUP BY: count rows in groups": (
        "SELECT column_name, COUNT(*) AS total\n"
        "FROM table_name\n"
        "GROUP BY column_name\n"
        "ORDER BY total DESC;"
    ),
    "JOIN: combine two tables": (
        "SELECT *\n"
        "FROM first_table\n"
        "JOIN second_table ON first_table.id = second_table.first_id;"
    ),
}


def menu_olustur(simge, yazi):
    return ft.PopupMenuButton(
        content=ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(simge, color=VURGU, size=18),
                    ft.Text(yazi, color=VURGU),
                ],
                tight=True,
            ),
            padding=10,
        ),
        tooltip=yazi,
    )


class SqlEkrani:
    def __init__(self, page, veritabani, sql_calisti, sonucu_aktar):
        self.page = page
        self.veritabani = veritabani
        self.sql_calisti = sql_calisti
        self.sonucu_aktar = sonucu_aktar
        self.basliklar = []
        self.satirlar = []
        self.gecmis = []
        self.sql_kutusu = ft.TextField(
            label="SQL command",
            hint_text="SELECT * FROM table_name;",
            multiline=True,
            align_label_with_hint=True,
            min_lines=5,
            max_lines=5,
        )
        self.mesaj = ft.Text(selectable=True, expand=True)
        self.sure = ft.Text(color=SOLUK)
        self.sonuc_yeri = ft.Container(expand=True)
        self.sablon_menusu = menu_olustur(ft.Icons.LIGHTBULB_OUTLINE, "Templates")
        for ad, sql in SABLONLAR.items():
            self.sablon_menusu.items.append(self.menu_satiri(ad, sql))
        self.gecmis_menusu = menu_olustur(ft.Icons.HISTORY, "History")
        self.gecmisi_goster()
        self.aktar_dugmesi = ft.TextButton(
            "Export result",
            icon=ft.Icons.DOWNLOAD,
            visible=False,
            on_click=self.aktar_tiklandi,
        )
        self.govde = ft.Column(
            controls=[
                self.sql_kutusu,
                ft.Row(
                    controls=[
                        ft.Button(
                            "Run",
                            icon=ft.Icons.PLAY_ARROW,
                            on_click=self.calistir_tiklandi,
                        ),
                        self.sablon_menusu,
                        self.gecmis_menusu,
                        self.mesaj,
                        self.sure,
                        self.aktar_dugmesi,
                    ]
                ),
                self.sonuc_yeri,
            ],
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            visible=False,
        )

    def menu_satiri(self, yazi, sql):
        return ft.PopupMenuItem(content=yazi, data=sql, on_click=self.sql_secildi)

    def sql_secildi(self, e):
        self.sql_kutusu.value = e.control.data
        self.page.update()

    def gecmise_ekle(self, sql):
        if sql in self.gecmis:
            self.gecmis.remove(sql)
        self.gecmis.insert(0, sql)
        self.gecmis = self.gecmis[:GECMIS_BOYU]
        self.gecmisi_goster()

    def gecmisi_goster(self):
        satirlar = []
        for sql in self.gecmis:
            yazi = " ".join(sql.split())
            if len(yazi) > 60:
                yazi = yazi[:60] + "..."
            satirlar.append(self.menu_satiri(yazi, sql))
        if not satirlar:
            satirlar.append(ft.PopupMenuItem(content="No queries yet", disabled=True))
        self.gecmis_menusu.items = satirlar

    async def aktar_tiklandi(self, e):
        await self.sonucu_aktar("query_result", self.basliklar, self.satirlar)

    def sonucu_temizle(self):
        self.mesaj.value = ""
        self.sure.value = ""
        self.sonuc_yeri.content = None
        self.aktar_dugmesi.visible = False
        self.basliklar = []
        self.satirlar = []

    def mesaji_yaz(self, metin, renk):
        self.mesaj.value = metin
        self.mesaj.color = renk

    def calistir_tiklandi(self, e):
        self.sonucu_temizle()
        sql = self.sql_kutusu.value.strip()
        if not sql:
            self.mesaji_yaz("Enter an SQL command.", HATA)
            self.page.update()
            return
        self.gecmise_ekle(sql)
        baslangic = time.perf_counter()
        try:
            basliklar, satirlar, etkilenen = self.veritabani.sql_calistir(sql)
        except sqlite3.Error as hata:
            self.mesaji_yaz(f"Could not run SQL: {hata}", HATA)
            self.page.update()
            return
        gecen_sure = (time.perf_counter() - baslangic) * 1000
        self.sure.value = f"{gecen_sure:.1f} ms"
        if basliklar:
            self.sonucu_goster(basliklar, satirlar)
        else:
            self.mesaji_yaz(f"Done. Rows affected: {etkilenen}", VURGU)
        self.sql_calisti()
        self.page.update()

    def sonucu_goster(self, basliklar, satirlar):
        self.basliklar = basliklar
        self.satirlar = satirlar
        self.aktar_dugmesi.visible = True
        toplam = len(satirlar)
        if toplam == OKUMA_SINIRI:
            self.mesaji_yaz(
                f"Showing the first {SONUC_SINIRI} rows. "
                f"Only {OKUMA_SINIRI} rows were read.",
                VURGU,
            )
        elif toplam > SONUC_SINIRI:
            self.mesaji_yaz(
                f"Showing the first {SONUC_SINIRI} of {toplam} rows.", VURGU
            )
        else:
            self.mesaji_yaz(f"Rows found: {toplam}", VURGU)
        self.sonuc_yeri.content = tablo_olustur(
            basliklar,
            [[hucre_yaz(deger) for deger in satir] for satir in satirlar[:SONUC_SINIRI]],
        )
