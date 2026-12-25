import flet as ft

from renkler import KREM, YESIL

HARF_GENISLIGI = 9
BOSLUK = 36
EN_GENIS_SUTUN = 400
EN_UZUN_YAZI = 100


def hucre_yaz(deger):
    if deger is None:
        return ft.Text("NULL", italic=True, color="grey")
    if isinstance(deger, bytes):
        return ft.Text(f"BLOB ({len(deger)} bytes)", italic=True, color="grey")
    metin = str(deger).replace("\n", " ")
    if len(metin) > EN_UZUN_YAZI:
        metin = metin[:EN_UZUN_YAZI] + "..."
    return ft.Text(metin)


def genislik_bul(yazilar):
    en_uzun = max(len(yazi.value) for yazi in yazilar)
    return min(en_uzun * HARF_GENISLIGI + BOSLUK, EN_GENIS_SUTUN)


def satir_olustur(yazilar, genislikler, renk=None):
    hucreler = []
    for yazi, genislik in zip(yazilar, genislikler):
        yazi.max_lines = 1
        yazi.overflow = ft.TextOverflow.ELLIPSIS
        hucreler.append(ft.Container(content=yazi, width=genislik, padding=12))
    return ft.Container(
        content=ft.Row(controls=hucreler, spacing=0),
        bgcolor=renk,
        border=ft.Border.only(bottom=ft.BorderSide(1, "grey300")),
    )


def tablo_olustur(basliklar, satirlar, sona_kaydir=False, satir_tiklandi=None):
    baslik_yazilari = [
        ft.Text(baslik, color=KREM, weight=ft.FontWeight.BOLD) for baslik in basliklar
    ]
    genislikler = [
        genislik_bul(sutun) for sutun in zip(baslik_yazilari, *satirlar)
    ]
    satir_kutulari = []
    for sira, satir in enumerate(satirlar):
        kutu = satir_olustur(satir, genislikler)
        kutu.data = sira
        kutu.on_click = satir_tiklandi
        kutu.ink = satir_tiklandi is not None
        satir_kutulari.append(kutu)
    tablo = ft.Column(
        controls=[
            satir_olustur(baslik_yazilari, genislikler, YESIL),
            ft.ListView(
                controls=satir_kutulari,
                expand=True,
                auto_scroll=sona_kaydir,
            ),
        ],
        width=sum(genislikler),
        spacing=0,
    )
    return ft.Row(
        controls=[tablo],
        scroll=ft.ScrollMode.AUTO,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )
