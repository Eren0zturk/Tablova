import json


def adlari_ayir(basliklar):
    adlar = []
    for baslik in basliklar:
        ad = baslik
        sira = 2
        while ad in adlar:
            ad = f"{baslik}_{sira}"
            sira += 1
        adlar.append(ad)
    return adlar


def json_yaz(yol, basliklar, satirlar):
    adlar = adlari_ayir(basliklar)
    kayitlar = []
    for satir in satirlar:
        degerler = [
            deger.hex() if isinstance(deger, bytes) else deger for deger in satir
        ]
        kayitlar.append(dict(zip(adlar, degerler)))
    metin = json.dumps(kayitlar, ensure_ascii=False, indent=4, allow_nan=False)
    veri = metin.encode("utf-8")
    with open(yol, "xb") as dosya:
        dosya.write(veri)
