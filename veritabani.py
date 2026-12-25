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

    def tablo_olustur(self, tablo, sutunlar):
        tanimlar = []
        anahtarlar = []
        for ad, tur, anahtar, zorunlu in sutunlar:
            tanim = f"{tirnakla(ad)} {tur}"
            if zorunlu:
                tanim = tanim + " NOT NULL"
            tanimlar.append(tanim)
            if anahtar:
                anahtarlar.append(tirnakla(ad))
        if anahtarlar:
            tanimlar.append(f"PRIMARY KEY ({', '.join(anahtarlar)})")
        self.baglanti.execute(
            f"CREATE TABLE {tirnakla(tablo)} ({', '.join(tanimlar)})"
        )

    def tablo_sil(self, tablo):
        self.baglanti.execute(f"DROP TABLE {tirnakla(tablo)}")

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

    def kimlik_sutunlari(self, tablo):
        rowid_yok = self.baglanti.execute(
            "SELECT wr FROM pragma_table_list WHERE schema = 'main' AND name = ?",
            (tablo,),
        ).fetchone()[0]
        sutunlar = self.sutunlari_getir(tablo)
        if rowid_yok:
            return [tirnakla(ad) for ad, tur, anahtar in sutunlar if anahtar]
        adlar = [sutun[0].lower() for sutun in sutunlar]
        for ad in ["rowid", "_rowid_", "oid"]:
            if ad not in adlar:
                return [ad]
        raise sqlite3.OperationalError("table has no usable row id")

    def satirlari_getir(self, tablo, aranan, sayfa):
        kimlik_sutunlari = self.kimlik_sutunlari(tablo)
        sql = f"SELECT {', '.join(kimlik_sutunlari)}, * FROM {tirnakla(tablo)}"
        sql += self.arama_kosulu(tablo, aranan)
        sql += " LIMIT :boyut OFFSET :atla"
        degerler = {
            "aranan": aranan,
            "boyut": SAYFA_BOYU,
            "atla": sayfa * SAYFA_BOYU,
        }
        satirlar = self.baglanti.execute(sql, degerler).fetchall()
        sinir = len(kimlik_sutunlari)
        return [(satir[:sinir], satir[sinir:]) for satir in satirlar]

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

    def kimlik_kosulu(self, tablo):
        kosullar = [f"{sutun} = ?" for sutun in self.kimlik_sutunlari(tablo)]
        return " WHERE " + " AND ".join(kosullar)

    def satir_guncelle(self, tablo, kimlik, degerler):
        atamalar = ", ".join(f"{tirnakla(sutun)} = ?" for sutun in degerler)
        sql = f"UPDATE {tirnakla(tablo)} SET {atamalar}" + self.kimlik_kosulu(tablo)
        self.baglanti.execute(sql, [*degerler.values(), *kimlik])

    def satir_sil(self, tablo, kimlik):
        sql = f"DELETE FROM {tirnakla(tablo)}" + self.kimlik_kosulu(tablo)
        self.baglanti.execute(sql, kimlik)
