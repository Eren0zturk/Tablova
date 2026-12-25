# Tablova

SQLite veritabanlarını açıp düzenlemek için Python ve Flet ile yazılan bir masaüstü uygulaması.
Üniversite Python dersi dönem projesidir. DB Browser for SQLite'ın işlevlerini örnek alır.

## Kurulum

Python 3.12 veya daha yeni bir sürüm gerekir.

```
pip install -r requirements.txt
python main.py
```

## Kullanım

- **Dosya aç:** Var olan bir SQLite dosyasını seçer.
- **Yeni oluştur:** Önce klasörü, sonra dosya adını sorar. Var olan bir dosyanın üzerine yazmaz.
- **Yeni tablo:** Tablonun adını ve sütunlarını sorar, tabloyu oluşturur.
- **Tabloyu sil:** Onay aldıktan sonra seçilen tabloyu siler.
- **SQL çalıştır:** Yazılan komutları çalıştırır, sonucu veya hatayı gösterir. Birden çok komuttan biri hata verirse hiçbiri uygulanmaz.
- **CSV içe aktar:** CSV dosyasından yeni bir tablo oluşturur. Dosyanın ilk satırı sütun adı olur.
- **CSV dışa aktar:** Seçilen tabloyu CSV dosyasına yazar. Var olan bir dosyanın üzerine yazmaz.
- **Veriler sekmesi:** Soldan seçilen tablonun satırlarını 50'şer gösterir ve bütün sütunlarda arama yapar.
- **Satır ekle:** Seçilen tabloya yeni satır ekler.
- **Satıra tıklama:** Satırı düzenleme ve silme formunu açar.
- **Kaydet:** Son kayıttan sonra yapılan bütün değişiklikleri dosyaya yazar.
- **Geri al:** Son kayıttan sonra yapılan bütün değişiklikleri siler.
- Kaydedilmemiş değişiklik varken çıkmadan veya başka dosyaya geçmeden önce uygulama sorar.
- **Yapı sekmesi:** Sütun adlarını, türlerini ve birincil anahtarı gösterir.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `main.py` | Uygulamayı başlatır, ekranları birleştirir |
| `veritabani.py` | sqlite3 işlemleri |
| `csv_islemleri.py` | CSV okuma ve yazma |
| `ekranlar/yan_menu.py` | Dosya düğmeleri ve tablo listesi |
| `ekranlar/veri_ekrani.py` | Satırları sayfa sayfa gösterir, arama yapar |
| `ekranlar/tablo.py` | Başlığı sabit duran tabloyu çizer |
| `ekranlar/tablo_formu.py` | Tablo oluşturma formu ve silme onayı |
| `ekranlar/sql_ekrani.py` | SQL yazma ve sonuç ekranı |
| `ekranlar/kayit.py` | Kaydet ve Geri al düğmeleri, kaydetme sorusu |
| `ekranlar/csv_ekrani.py` | CSV aktarma pencereleri |
| `ekranlar/satir_formu.py` | Satır ekleme, düzenleme ve silme formu |
| `ekranlar/mesaj.py` | Bilgi ve hata mesajlarını gösterir |
| `ekranlar/yapi_ekrani.py` | Sütunları gösterir |
| `renkler.py` | Uygulamanın renkleri |

## 1. aşama

- [x] Veritabanı dosyası açma ve oluşturma
- [x] Tabloları ve sütunları gösterme
- [x] Verileri görme, arama, ekleme, düzenleme, silme
- [x] Tablo oluşturma ve silme
- [x] SQL çalıştırma ve hatayı gösterme
- [x] Değişiklikleri kaydetme veya geri alma
- [x] CSV içe ve dışa aktarma
