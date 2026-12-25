import csv
import io
import re

AYRACLAR = [",", ";", "\t"]
TAM_SAYI = r"-?(0|[1-9][0-9]{0,17})"
ONDALIK_SAYI = r"-?(0|[1-9][0-9]{0,14})(\.[0-9]{1,15})?"


def metni_coz(veri):
    try:
        metin = veri.decode("utf-8-sig")
    except UnicodeDecodeError:
        metin = veri.decode("cp1254")
    if "\0" in metin:
        raise ValueError("file encoding is not supported")
    return metin


def csv_oku(yol):
    with open(yol, "rb") as dosya:
        metin = metni_coz(dosya.read())
    ilk_satir = metin.split("\n")[0]
    ayrac = max(AYRACLAR, key=ilk_satir.count)
    okuyucu = csv.reader(io.StringIO(metin, newline=""), delimiter=ayrac)
    satirlar = [satir for satir in okuyucu if satir]
    if not satirlar:
        raise ValueError("file is empty")
    basliklar = []
    for sira, baslik in enumerate(satirlar[0], start=1):
        basliklar.append(baslik.strip() or f"column_{sira}")
    veriler = []
    for sira, satir in enumerate(satirlar[1:], start=2):
        if len(satir) > len(basliklar):
            raise ValueError(f"row {sira} has more values than the header")
        eksik = len(basliklar) - len(satir)
        veriler.append([deger or None for deger in satir] + [None] * eksik)
    return basliklar, veriler


def tur_bul(degerler):
    dolu_degerler = [deger for deger in degerler if deger is not None]
    if not dolu_degerler:
        return "TEXT"
    if all(re.fullmatch(TAM_SAYI, deger) for deger in dolu_degerler):
        return "INTEGER"
    if all(re.fullmatch(ONDALIK_SAYI, deger) for deger in dolu_degerler):
        return "REAL"
    return "TEXT"


def csv_yaz(yol, basliklar, satirlar, ayrac):
    metin = io.StringIO(newline="")
    yazici = csv.writer(metin, delimiter=ayrac)
    yazici.writerow(basliklar)
    for satir in satirlar:
        yazici.writerow(
            [deger.hex() if isinstance(deger, bytes) else deger for deger in satir]
        )
    veri = metin.getvalue().encode("utf-8-sig")
    with open(yol, "xb") as dosya:
        dosya.write(veri)
