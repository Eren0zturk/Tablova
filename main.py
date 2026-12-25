import os

import flet as ft

from ekranlar.csv_ekrani import CsvEkrani
from ekranlar.kayit import Kayit
from ekranlar.sql_ekrani import SqlEkrani
from ekranlar.tablo_formu import TabloFormu
from ekranlar.veri_ekrani import VeriEkrani
from ekranlar.yan_menu import YanMenu
from ekranlar.yapi_ekrani import YapiEkrani
from renkler import KIRMIZI, KREM, YESIL
from veritabani import Veritabani

KLASOR = os.path.dirname(os.path.abspath(__file__))


def main(page):
    page.title = "Tablova"
    page.window.icon = os.path.join(KLASOR, "assets", "simge.ico")
    page.window.width = 1100
    page.window.height = 700
    page.theme = ft.Theme(color_scheme_seed=YESIL)
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = KREM
    page.padding = 0

    veritabani = Veritabani()
    veri_ekrani = VeriEkrani(page, veritabani)
    yapi_ekrani = YapiEkrani()
    baslik = ft.Text(
        "Başlamak için bir veritabanı aç veya yeni oluştur.",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=YESIL,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        expand=True,
    )
    yapi_ekrani.govde.visible = False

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
                ft.TabBar(tabs=[ft.Tab(label="Veriler"), ft.Tab(label="Yapı")]),
                veri_ekrani.govde,
                yapi_ekrani.govde,
            ],
        ),
    )

    def tablo_sil_tiklandi(e):
        tablo_formu.silmeyi_sor(baslik.value)

    tablo_sil_dugmesi = ft.TextButton(
        "Tabloyu sil",
        icon=ft.Icons.DELETE_OUTLINE,
        style=ft.ButtonStyle(color=KIRMIZI),
        on_click=tablo_sil_tiklandi,
    )

    async def csv_ver_tiklandi(e):
        await csv_ekrani.disa_aktar(baslik.value)

    csv_ver_dugmesi = ft.TextButton(
        "CSV dışa aktar",
        icon=ft.Icons.DOWNLOAD,
        on_click=csv_ver_tiklandi,
    )
    tablo_dugmeleri = ft.Row(
        controls=[csv_ver_dugmesi, tablo_sil_dugmesi],
        visible=False,
    )

    def dosya_degisti():
        sql_ekrani.govde.visible = False
        sql_ekrani.sonucu_temizle()
        sekmeler.visible = False
        tablo_dugmeleri.visible = False
        if veritabani.tablolari_getir():
            baslik.value = "Verilerini görmek için soldan bir tablo seç."
        else:
            baslik.value = "Bu veritabanında henüz tablo yok."

    def tablo_secildi(tablo):
        veri_ekrani.tablo_goster(tablo)
        yapi_ekrani.sutunlari_goster(veritabani.sutunlari_getir(tablo))
        baslik.value = tablo
        sql_ekrani.govde.visible = False
        sekmeler.visible = True
        tablo_dugmeleri.visible = True

    def tablo_olusturuldu(tablo):
        yan_menu.tablolari_goster()
        yan_menu.tabloyu_sec(tablo)

    def tablo_silindi():
        yan_menu.tablolari_goster()
        dosya_degisti()
        page.update()

    def sql_ac():
        baslik.value = "SQL çalıştır"
        sekmeler.visible = False
        tablo_dugmeleri.visible = False
        sql_ekrani.govde.visible = True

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

    async def uygulamayi_kapat():
        veritabani.kapat()
        await page.window.destroy()

    async def pencere_olayi(e):
        if e.type == ft.WindowEventType.CLOSE:
            await kayit.kaydetmeyi_sor(uygulamayi_kapat)

    page.window.prevent_close = True
    page.window.on_event = pencere_olayi
    kayit = Kayit(page, veritabani, geri_alindi)
    veritabani.degisince = kayit.dugmeleri_ayarla
    sql_ekrani = SqlEkrani(page, veritabani, sql_calisti)
    tablo_formu = TabloFormu(page, veritabani, tablo_olusturuldu, tablo_silindi)
    csv_ekrani = CsvEkrani(page, veritabani, tablo_olusturuldu)
    yan_menu = YanMenu(
        page,
        veritabani,
        kayit,
        dosya_degisti,
        tablo_secildi,
        tablo_formu.yeni_tablo,
        sql_ac,
        csv_ekrani.ice_aktar_tiklandi,
    )

    page.add(
        ft.Row(
            controls=[
                yan_menu.govde,
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(controls=[baslik, tablo_dugmeleri]),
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
