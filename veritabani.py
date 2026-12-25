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
        if os.path.exists(yol):
            raise FileExistsError("Bu adda bir dosya zaten var. Başka bir ad yaz.")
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

    def tablolari_getir(self):
        satirlar = self.baglanti.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall()
        return [satir[0] for satir in satirlar if not satir[0].startswith("sqlite_")]

    def sutunlari_getir(self, tablo):
        return self.baglanti.execute(
            "SELECT name, type, pk FROM pragma_table_xinfo(?) WHERE hidden != 1",
            (tablo,),
        ).fetchall()
