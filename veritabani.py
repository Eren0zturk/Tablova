import os
import sqlite3

SAYFA_BOYU = 50


def sadelestir(metin):
    return metin.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()


def iceriyor(deger, aranan):
    if deger is None or isinstance(deger, bytes):
        return False
    return sadelestir(aranan) in sadelestir(str(deger))


def tirnakla(ad):
    return '"' + ad.replace('"', '""') + '"'


class Veritabani:
    def __init__(self):
        self.baglanti = None
        self.yol = None

    def ac(self, yol):
        if not os.path.isfile(yol):
            raise FileNotFoundError("File not found.")
        self.baglan(yol)

    def olustur(self, yol):
        if os.path.exists(yol):
            raise FileExistsError("A file with this name already exists. Enter another name.")
        self.baglan(yol)

    def baglan(self, yol):
        yeni_baglanti = sqlite3.connect(yol, autocommit=False)
        try:
            yeni_baglanti.execute("SELECT name FROM sqlite_master").fetchall()
        except sqlite3.Error:
            yeni_baglanti.close()
            raise
        yeni_baglanti.create_function("iceriyor", 2, iceriyor)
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

    def arama_kosulu(self, tablo, aranan):
        if not aranan:
            return ""
        kosullar = []
        for sutun in self.sutunlari_getir(tablo):
            kosullar.append(f"iceriyor({tirnakla(sutun[0])}, :aranan)")
        return " WHERE " + " OR ".join(kosullar)

    def satir_sayisi(self, tablo, aranan):
        sql = f"SELECT COUNT(*) FROM {tirnakla(tablo)}"
        sql += self.arama_kosulu(tablo, aranan)
        return self.baglanti.execute(sql, {"aranan": aranan}).fetchone()[0]

    def satirlari_getir(self, tablo, aranan, sayfa):
        sql = f"SELECT * FROM {tirnakla(tablo)}"
        sql += self.arama_kosulu(tablo, aranan)
        sql += " LIMIT :boyut OFFSET :atla"
        degerler = {
            "aranan": aranan,
            "boyut": SAYFA_BOYU,
            "atla": sayfa * SAYFA_BOYU,
        }
        return self.baglanti.execute(sql, degerler).fetchall()

    def yazilabilir_sutunlar(self, tablo):
        return self.baglanti.execute(
            "SELECT name, type FROM pragma_table_xinfo(?) WHERE hidden = 0",
            (tablo,),
        ).fetchall()

    def satir_ekle(self, tablo, degerler):
        sql = f"INSERT INTO {tirnakla(tablo)}"
        if degerler:
            sutunlar = ", ".join(tirnakla(sutun) for sutun in degerler)
            isaretler = ", ".join("?" for sutun in degerler)
            sql += f" ({sutunlar}) VALUES ({isaretler})"
        else:
            sql += " DEFAULT VALUES"
        self.baglanti.execute(sql, list(degerler.values()))
