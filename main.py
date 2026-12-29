import os
import sqlite3

import flet as ft

from ekranlar.csv_ekrani import CsvEkrani
from ekranlar.kayit import Kayit
from ekranlar.mesaj import hata_goster
from ekranlar.ozet_ekrani import OzetEkrani
from ekranlar.sql_ekrani import SqlEkrani
from ekranlar.tablo_formu import TabloFormu
from ekranlar.veri_ekrani import VeriEkrani
from ekranlar.yan_menu import YanMenu
from ekranlar.yapi_ekrani import YapiEkrani
from ekranlar.yapi_formu import YapiFormu
from renkler import ACIK_TEMA, HATA, KOYU_TEMA, VURGU
from veritabani import Veritabani

KLASOR = os.path.dirname(os.path.abspath(__file__))


def main(page):
    page.title = "Tablova"
    page.window.icon = os.path.join(KLASOR, "assets", "simge.ico")
    page.window.width = 1200
    page.window.height = 780
    page.window.min_width = 1000
    page.window.min_height = 700
    page.theme = ACIK_TEMA
    page.dark_theme = KOYU_TEMA
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0

    veritabani = Veritabani()
    veri_ekrani = VeriEkrani(page, veritabani)
    baslik = ft.Text(
        "Welcome to Tablova",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=VURGU,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )

    def tabloyu_yenile(tablo):
        yan_menu.tablolari_goster()
        yan_menu.tabloyu_sec(tablo)

    yapi_formu = YapiFormu(page, veritabani, tabloyu_yenile)
    yapi_ekrani = YapiEkrani(veritabani, yapi_formu)

    def sekme_degisti(e):
        veri_ekrani.govde.visible = sekmeler.selected_index == 0
        yapi_ekrani.govde.visible = sekmeler.selected_index == 1
        page.update()

    sekmeler = ft.Tabs(
        length=2,
        on_change=sekme_degisti,
        expand=True,
        visible=False,
        content=ft.Column(
            controls=[
                ft.TabBar(tabs=[ft.Tab(label="Data"), ft.Tab(label="Structure")]),
                veri_ekrani.govde,
                yapi_ekrani.govde,
            ],
        ),
    )

    def tablo_sil_tiklandi(e):
        tablo_formu.silmeyi_sor(baslik.value)

    tablo_sil_dugmesi = ft.TextButton(
        "Delete table",
        icon=ft.Icons.DELETE_OUTLINE,
        style=ft.ButtonStyle(color=HATA),
        on_click=tablo_sil_tiklandi,
    )

    async def csv_ver_tiklandi(e):
        await csv_ekrani.disa_aktar(baslik.value)

    csv_ver_dugmesi = ft.TextButton(
        "Export",
        icon=ft.Icons.DOWNLOAD,
        on_click=csv_ver_tiklandi,
    )
    tablo_dugmeleri = ft.Row(
        controls=[csv_ver_dugmesi, tablo_sil_dugmesi],
        visible=False,
    )

    def ekrani_sec(ekran):
        ozet_ekrani.govde.visible = ekran == "ozet"
        sekmeler.visible = ekran == "tablo"
        tablo_dugmeleri.visible = ekran == "tablo"
        sql_ekrani.govde.visible = ekran == "sql"

    def ozet_ac():
        baslik.value = "Dashboard"
        ekrani_sec("ozet")
        try:
            ozet_ekrani.ozeti_goster()
        except (OSError, sqlite3.Error) as hata:
            ozet_ekrani.govde.controls = []
            hata_goster(page, f"Could not read database: {hata}")

    def dosya_degisti():
        sql_ekrani.sonucu_temizle()
        ozet_ac()

    def tablo_secildi(tablo):
        veri_ekrani.tablo_goster(tablo)
        yapi_ekrani.tablo_goster(tablo)
        baslik.value = tablo
        ekrani_sec("tablo")

    def tablo_silindi():
        yan_menu.tablolari_goster()
        dosya_degisti()
        page.update()

    def sql_ac():
        baslik.value = "Run SQL"
        ekrani_sec("sql")

    def sql_calisti():
        yan_menu.tablolari_goster()

    def geri_alindi():
        yan_menu.tablolari_goster()
        if sekmeler.visible and baslik.value in veritabani.tablolari_getir():
            yan_menu.tabloyu_sec(baslik.value)
        elif sql_ekrani.govde.visible:
            sql_ekrani.sonucu_temizle()
        else:
            dosya_degisti()
        page.update()

    def kaydedildi():
        if ozet_ekrani.govde.visible:
            ozet_ac()

    async def uygulamayi_kapat():
        veritabani.kapat()
        await page.window.destroy()

    async def pencere_olayi(e):
        if e.type == ft.WindowEventType.CLOSE:
            await kayit.kaydetmeyi_sor(uygulamayi_kapat)

    page.window.prevent_close = True
    page.window.on_event = pencere_olayi
    kayit = Kayit(page, veritabani, geri_alindi, kaydedildi)
    veritabani.degisince = kayit.dugmeleri_ayarla
    tablo_formu = TabloFormu(page, veritabani, tabloyu_yenile, tablo_silindi)
    csv_ekrani = CsvEkrani(page, veritabani, tabloyu_yenile)
    sql_ekrani = SqlEkrani(page, veritabani, sql_calisti, csv_ekrani.sonucu_aktar)
    yan_menu = YanMenu(
        page,
        veritabani,
        kayit,
        dosya_degisti,
        tablo_secildi,
        ozet_ac,
        tablo_formu.yeni_tablo,
        sql_ac,
        csv_ekrani.ice_aktar_tiklandi,
    )

    ozet_ekrani = OzetEkrani(veritabani, yan_menu.tabloyu_sec)

    page.add(
        ft.Row(
            controls=[
                yan_menu.govde,
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(controls=[baslik, tablo_dugmeleri]),
                            ozet_ekrani.govde,
                            sekmeler,
                            sql_ekrani.govde,
                        ]
                    ),
                    padding=30,
                    expand=True,
                ),
            ],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


if __name__ == "__main__":
    ft.run(main)
