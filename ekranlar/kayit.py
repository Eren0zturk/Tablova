import sqlite3

import flet as ft

from ekranlar.mesaj import bilgi_goster, hata_goster
from renkler import HATA, KIRMIZI, KREM, YESIL


class Kayit:
    def __init__(self, page, veritabani, geri_alindi, kaydedildi):
        self.page = page
        self.veritabani = veritabani
        self.geri_alindi = geri_alindi
        self.kaydedildi = kaydedildi
        self.devam = None
        self.pencere = ft.AlertDialog()
        self.kaydet_dugmesi = ft.Button(
            "Save",
            icon=ft.Icons.SAVE,
            width=95,
            style=ft.ButtonStyle(padding=0),
            bgcolor=KREM,
            color=YESIL,
            on_click=self.kaydet_tiklandi,
        )
        self.geri_al_dugmesi = ft.Button(
            "Undo",
            icon=ft.Icons.UNDO,
            width=95,
            style=ft.ButtonStyle(padding=0),
            bgcolor=KREM,
            color=YESIL,
            on_click=self.geri_al_tiklandi,
        )
        self.govde = ft.Row(
            controls=[self.kaydet_dugmesi, self.geri_al_dugmesi],
            visible=False,
        )

    def dugmeleri_ayarla(self):
        degisti = self.veritabani.degisti
        self.govde.visible = True
        for dugme in [self.kaydet_dugmesi, self.geri_al_dugmesi]:
            dugme.disabled = not degisti
            dugme.opacity = 1 if degisti else 0.5

    def kaydet(self):
        try:
            self.veritabani.kaydet()
        except sqlite3.Error as hata:
            hata_goster(self.page, f"Could not save changes: {hata}")
            return False
        self.kaydedildi()
        self.page.update()
        return True

    def kaydet_tiklandi(self, e):
        if self.veritabani.degisti and self.kaydet():
            bilgi_goster(self.page, "Changes saved")

    def pencere_ac(self, baslik, aciklama, dugmeler):
        if self.pencere.open:
            return
        self.pencere = ft.AlertDialog(
            modal=True,
            title=baslik,
            content=ft.Text(aciklama),
            actions=[ft.TextButton("Cancel", on_click=self.vazgec_tiklandi), *dugmeler],
        )
        self.page.show_dialog(self.pencere)

    def pencereyi_kapat(self):
        self.pencere.open = False
        self.page.update()

    def vazgec_tiklandi(self, e):
        self.pencereyi_kapat()

    def geri_al_tiklandi(self, e):
        self.pencere_ac(
            "Undo changes?",
            "All changes made since the last save will be lost.",
            [
                ft.Button(
                    "Yes, undo",
                    bgcolor=KIRMIZI,
                    color="white",
                    on_click=self.geri_alma_onaylandi,
                )
            ],
        )

    def geri_alma_onaylandi(self, e):
        if not self.pencere.open:
            return
        self.pencereyi_kapat()
        try:
            self.veritabani.geri_al()
        except sqlite3.Error as hata:
            hata_goster(self.page, f"Could not undo changes: {hata}")
            return
        self.geri_alindi()
        bilgi_goster(self.page, "Changes undone")

    async def kaydetmeyi_sor(self, devam):
        if not self.veritabani.degisti:
            await devam()
            return
        self.devam = devam
        self.pencere_ac(
            "Unsaved changes",
            "If you continue without saving, your changes will be lost.",
            [
                ft.TextButton(
                    "Continue without saving",
                    style=ft.ButtonStyle(color=HATA),
                    on_click=self.kaydetmeden_devam_tiklandi,
                ),
                ft.Button("Save", on_click=self.kaydet_ve_devam_tiklandi),
            ],
        )

    async def kaydetmeden_devam_tiklandi(self, e):
        if not self.pencere.open:
            return
        self.pencereyi_kapat()
        await self.devam()

    async def kaydet_ve_devam_tiklandi(self, e):
        if not self.pencere.open:
            return
        self.pencereyi_kapat()
        if self.kaydet():
            await self.devam()
