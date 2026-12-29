import flet as ft

from renkler import CIZGI, KART, KREM, SOLUK, VURGU, YESIL


def boyutu_yaz(bayt):
    if bayt < 1024:
        return f"{bayt} B"
    if bayt < 1024 * 1024:
        return f"{bayt / 1024:.1f} KB"
    return f"{bayt / (1024 * 1024):.1f} MB"


def sayi_karti(simge, sayi, aciklama):
    return ft.Container(
        col=3,
        bgcolor=YESIL,
        border_radius=14,
        padding=18,
        content=ft.Column(
            controls=[
                ft.Icon(simge, color=KREM),
                ft.Text(
                    sayi,
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    color=KREM,
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
                ft.Text(aciklama, color=KREM),
            ],
            spacing=4,
        ),
    )


def beyaz_kart(icerik, tiklandi=None):
    return ft.Container(
        col=4,
        bgcolor=KART,
        border=ft.Border.all(1, CIZGI),
        border_radius=14,
        padding=18,
        content=ft.Column(controls=icerik, spacing=8),
        ink=tiklandi is not None,
        on_click=tiklandi,
    )


def kart_basligi(simge, metin):
    return ft.Row(
        controls=[
            ft.Icon(simge, color=VURGU),
            ft.Text(
                metin,
                size=16,
                weight=ft.FontWeight.BOLD,
                expand=True,
                max_lines=1,
                overflow=ft.TextOverflow.ELLIPSIS,
            ),
        ]
    )


class OzetEkrani:
    def __init__(self, veritabani, karta_tiklandi):
        self.veritabani = veritabani
        self.karta_tiklandi = karta_tiklandi
        self.govde = ft.Column(
            expand=True,
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self.karsilamayi_goster()

    def karsilamayi_goster(self):
        bilgiler = [
            (ft.Icons.TABLE_CHART, "Browse and edit", "View, search, add and edit rows."),
            (ft.Icons.CODE, "Run SQL", "Write a query and see the result."),
            (ft.Icons.SWAP_VERT, "Import and export", "Move your data in and out."),
        ]
        kartlar = []
        for simge, baslik, aciklama in bilgiler:
            kartlar.append(beyaz_kart([kart_basligi(simge, baslik), ft.Text(aciklama)]))
        self.govde.controls = [
            ft.Text("Open a database or create a new one to get started.", size=16),
            ft.ResponsiveRow(controls=kartlar),
        ]

    def ozeti_goster(self):
        tablolar = self.veritabani.tablo_ozetleri()
        toplam_satir = sum(satir for ad, satir, sutun in tablolar)
        toplam_sutun = sum(sutun for ad, satir, sutun in tablolar)
        boyut = boyutu_yaz(self.veritabani.dosya_boyutu())
        self.govde.controls = [
            ft.ResponsiveRow(
                controls=[
                    sayi_karti(ft.Icons.TABLE_CHART, str(len(tablolar)), "Tables"),
                    sayi_karti(ft.Icons.TABLE_ROWS, str(toplam_satir), "Rows"),
                    sayi_karti(ft.Icons.VIEW_COLUMN, str(toplam_sutun), "Columns"),
                    sayi_karti(ft.Icons.SAVE, boyut, "File size"),
                ]
            )
        ]
        if not tablolar:
            self.govde.controls.append(ft.Text("This database has no tables yet.", size=16))
            return
        kartlar = []
        for ad, satir, sutun in tablolar:
            kartlar.append(self.tablo_karti(ad, satir, sutun, toplam_satir))
        self.govde.controls.append(
            ft.Text("Click a table to see its data.", size=16),
        )
        self.govde.controls.append(ft.ResponsiveRow(controls=kartlar))

    def tablo_karti(self, ad, satir, sutun, toplam_satir):
        pay = satir / toplam_satir if toplam_satir else 0
        kart = beyaz_kart(
            [
                kart_basligi(ft.Icons.TABLE_CHART, ad),
                ft.Text(f"Rows: {satir}   Columns: {sutun}"),
                ft.ProgressBar(value=pay, color=VURGU, bgcolor=CIZGI, border_radius=4),
                ft.Text(f"{pay:.0%} of all rows", size=12, color=SOLUK),
            ],
            self.kart_tiklandi,
        )
        kart.data = ad
        return kart

    def kart_tiklandi(self, e):
        self.karta_tiklandi(e.control.data)
