import os
import sqlite3


class Veritabani:
    def __init__(self):
        self.baglanti = None
        self.yol = None

    def ac(self, yol):
        if not os.path.isfile(yol):
            raise FileNotFoundError("Dosya bulunamadı.")
        self.baglan(yol)

    def olustur(self, yol):
        if os.path.exists(yol) and os.path.getsize(yol) > 0:
            raise FileExistsError("Bu dosya zaten var ve boş değil. Başka bir ad seç.")
        self.baglan(yol)

    def baglan(self, yol):
        yeni_baglanti = sqlite3.connect(yol, autocommit=False)
        try:
            yeni_baglanti.execute("SELECT name FROM sqlite_master").fetchall()
        except sqlite3.Error:
            yeni_baglanti.close()
            raise
        self.kapat()
        self.baglanti = yeni_baglanti
        self.yol = yol

    def kapat(self):
        if self.baglanti is not None:
            self.baglanti.close()
        self.baglanti = None
        self.yol = None
