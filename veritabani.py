import os
import sqlite3

SAYFA_BOYU = 50
SONUC_SINIRI = 500
OKUMA_SINIRI = 100000
TURKCE_HARFLER = {
    "ç": "c~",
    "ğ": "g~",
    "ı": "h~",
    "ö": "o~",
    "ş": "s~",
    "ü": "u~",
}


def sadelestir(metin):
    return metin.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()


def iceriyor(deger, aranan):
    if deger is None or isinstance(deger, bytes):
        return False
    return sadelestir(aranan) in sadelestir(str(deger))


def sira_anahtari(deger):
    if not isinstance(deger, str):
        return deger
    metin = deger.replace("I", "ı").replace("İ", "i").lower()
    for harf, karsilik in TURKCE_HARFLER.items():
        metin = metin.replace(harf, karsilik)
    return metin


def tirnakla(ad):
    return '"' + ad.replace('"', '""') + '"'


def komutlara_ayir(sql):
    komutlar = []
    komut = ""
    for harf in sql:
        komut += harf
        if harf == ";" and sqlite3.complete_statement(komut):
            komutlar.append(komut)
            komut = ""
    if komut.strip():
        komutlar.append(komut)
    return komutlar


def islem_komutunu_engelle(tur, *bilgiler):
    if tur in (sqlite3.SQLITE_TRANSACTION, sqlite3.SQLITE_SAVEPOINT):
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK


class Veritabani:
    def __init__(self):
        self.baglanti = None
        self.yol = None
        self.degisti = False
        self.degisince = None

    def ac(self, yol):
        if not os.path.isfile(yol):
            raise FileNotFoundError("File not found.")
        self.baglan(yol)

    def olustur(self, yol):
        if os.path.exists(yol):
            raise FileExistsError("A file with this name already exists. Enter another name.")
        self.baglan(yol)

    def baglan(self, yol):
        yeni_baglanti = sqlite3.connect(yol, autocommit=True)
        try:
            yeni_baglanti.execute("SELECT name FROM sqlite_master").fetchall()
        except sqlite3.Error:
            yeni_baglanti.close()
            raise
        yeni_baglanti.execute("PRAGMA foreign_keys = ON")
        yeni_baglanti.autocommit = False
        yeni_baglanti.create_function("iceriyor", 2, iceriyor)
        yeni_baglanti.create_function("sira_anahtari", 1, sira_anahtari)
        self.kapat()
        self.baglanti = yeni_baglanti
        self.yol = yol
        self.degisikligi_ayarla(False)

    def kapat(self):
        if self.baglanti is not None:
            self.baglanti.close()
        self.baglanti = None
        self.yol = None

    def yaz(self, sql, degerler=()):
        try:
            self.baglanti.execute(sql, degerler)
        except sqlite3.Error:
            self.islemi_surdur()
            raise
        self.degisikligi_ayarla(True)

    def degisikligi_ayarla(self, degisti):
        self.degisti = degisti
        if self.degisince is not None:
            self.degisince()

    def kaydet(self):
        self.baglanti.commit()
        self.degisikligi_ayarla(False)

    def geri_al(self):
        self.baglanti.rollback()
        self.degisikligi_ayarla(False)

    def islemi_surdur(self):
        if not self.baglanti.in_transaction:
            self.baglanti.execute("BEGIN")
            self.degisikligi_ayarla(False)

    def noktaya_don(self):
        if self.baglanti.in_transaction:
            self.baglanti.execute("ROLLBACK TO nokta")
            self.baglanti.execute("RELEASE nokta")
        self.islemi_surdur()

    def sql_calistir(self, sql):
        basliklar = []
        satirlar = []
        yazildi = False
        onceki_degisiklik = self.baglanti.total_changes
        self.baglanti.execute("SAVEPOINT nokta")
        self.baglanti.set_authorizer(islem_komutunu_engelle)
        try:
            for komut in komutlara_ayir(sql):
                imlec = self.baglanti.execute(komut)
                if imlec.description:
                    basliklar = [sutun[0] for sutun in imlec.description]
                    satirlar = imlec.fetchmany(OKUMA_SINIRI)
                else:
                    yazildi = True
                imlec.close()
        except sqlite3.Error as hata:
            self.baglanti.set_authorizer(None)
            self.noktaya_don()
            if str(hata) == "not authorized":
                raise sqlite3.OperationalError(
                    "transaction commands are not allowed here"
                )
            raise
        self.baglanti.set_authorizer(None)
        self.baglanti.execute("RELEASE nokta")
        etkilenen = self.baglanti.total_changes - onceki_degisiklik
        if yazildi or etkilenen:
            self.degisikligi_ayarla(True)
        return basliklar, satirlar, etkilenen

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

    def sutun_bilgileri(self, tablo):
        return self.baglanti.execute(
            'SELECT name, type, pk, "notnull", dflt_value '
            "FROM pragma_table_xinfo(?) WHERE hidden != 1",
            (tablo,),
        ).fetchall()

    def baglari_getir(self, tablo):
        satirlar = self.baglanti.execute(
            'SELECT "from", "table" FROM pragma_foreign_key_list(?)', (tablo,)
        ).fetchall()
        return dict(satirlar)

    def anahtar_sutunlari(self, tablo):
        return [ad for ad, tur, anahtar in self.sutunlari_getir(tablo) if anahtar]

    def baglanabilir_tablolar(self):
        tablolar = []
        for tablo in self.tablolari_getir():
            if len(self.anahtar_sutunlari(tablo)) == 1:
                tablolar.append(tablo)
        return tablolar

    def tablo_ozetleri(self):
        ozetler = []
        for tablo in self.tablolari_getir():
            satir = self.satir_sayisi(tablo, "")
            sutun = len(self.sutunlari_getir(tablo))
            ozetler.append((tablo, satir, sutun))
        return ozetler

    def dosya_boyutu(self):
        return os.path.getsize(self.yol)

    def tablo_olustur(self, tablo, sutunlar, baglar=()):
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
        for sutun, hedef in baglar:
            hedef_sutun = self.anahtar_sutunlari(hedef)[0]
            tanimlar.append(
                f"FOREIGN KEY ({tirnakla(sutun)}) "
                f"REFERENCES {tirnakla(hedef)} ({tirnakla(hedef_sutun)})"
            )
        self.yaz(f"CREATE TABLE {tirnakla(tablo)} ({', '.join(tanimlar)})")

    def tabloyu_doldur(self, tablo, sutunlar, satirlar):
        onceki_durum = self.degisti
        isaretler = ", ".join("?" for sutun in sutunlar)
        self.baglanti.execute("SAVEPOINT nokta")
        try:
            self.tablo_olustur(tablo, sutunlar)
            self.baglanti.executemany(
                f"INSERT INTO {tirnakla(tablo)} VALUES ({isaretler})", satirlar
            )
        except sqlite3.Error:
            self.noktaya_don()
            self.degisikligi_ayarla(onceki_durum)
            raise
        self.baglanti.execute("RELEASE nokta")

    def butun_satirlar(self, tablo):
        return self.baglanti.execute(f"SELECT * FROM {tirnakla(tablo)}").fetchall()

    def sutun_ekle(self, tablo, ad, tur, zorunlu, varsayilan):
        sql = f"ALTER TABLE {tirnakla(tablo)} ADD COLUMN {tirnakla(ad)} {tur}"
        if zorunlu:
            sql += " NOT NULL"
        if varsayilan:
            sql += " DEFAULT '" + varsayilan.replace("'", "''") + "'"
        self.yaz(sql)

    def tablo_adini_degistir(self, tablo, yeni_ad):
        self.yaz(f"ALTER TABLE {tirnakla(tablo)} RENAME TO {tirnakla(yeni_ad)}")

    def tablo_sil(self, tablo):
        self.yaz(f"DROP TABLE {tirnakla(tablo)}")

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

    def satirlari_getir(self, tablo, aranan, sayfa, siralanan=None, azalan=False):
        kimlik_sutunlari = self.kimlik_sutunlari(tablo)
        sql = f"SELECT {', '.join(kimlik_sutunlari)}, * FROM {tirnakla(tablo)}"
        sql += self.arama_kosulu(tablo, aranan)
        if siralanan:
            yon = "DESC" if azalan else "ASC"
            sql += f" ORDER BY sira_anahtari({tirnakla(siralanan)}) {yon}, "
            sql += ", ".join(kimlik_sutunlari)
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
            'SELECT name, type, pk, "notnull", dflt_value '
            "FROM pragma_table_xinfo(?) WHERE hidden = 0",
            (tablo,),
        ).fetchall()

    def otomatik_numarali(self, tablo):
        anahtar_dizini = self.baglanti.execute(
            "SELECT name FROM pragma_index_list(?) WHERE origin = 'pk'",
            (tablo,),
        ).fetchone()
        return anahtar_dizini is None

    def satir_ekle(self, tablo, degerler):
        sql = f"INSERT INTO {tirnakla(tablo)}"
        if degerler:
            sutunlar = ", ".join(tirnakla(sutun) for sutun in degerler)
            isaretler = ", ".join("?" for sutun in degerler)
            sql += f" ({sutunlar}) VALUES ({isaretler})"
        else:
            sql += " DEFAULT VALUES"
        self.yaz(sql, list(degerler.values()))

    def kimlik_kosulu(self, tablo):
        kosullar = [f"{sutun} = ?" for sutun in self.kimlik_sutunlari(tablo)]
        return " WHERE " + " AND ".join(kosullar)

    def satir_guncelle(self, tablo, kimlik, degerler):
        atamalar = ", ".join(f"{tirnakla(sutun)} = ?" for sutun in degerler)
        sql = f"UPDATE {tirnakla(tablo)} SET {atamalar}" + self.kimlik_kosulu(tablo)
        self.yaz(sql, [*degerler.values(), *kimlik])

    def satir_sil(self, tablo, kimlik):
        sql = f"DELETE FROM {tirnakla(tablo)}" + self.kimlik_kosulu(tablo)
        self.yaz(sql, kimlik)
