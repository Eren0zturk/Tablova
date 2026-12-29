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

Uygulamanın arayüzü İngilizcedir.

- **Open file:** Var olan bir SQLite dosyasını seçer.
- **Create new:** Önce klasörü, sonra dosya adını sorar. Var olan bir dosyanın üzerine yazmaz.
- **Dashboard:** Tablo, satır ve sütun sayılarını, dosya boyutunu ve her tablonun kartını gösterir. Karta tıklayınca tablo açılır.
- **Ay / güneş simgesi:** Koyu ve açık tema arasında geçiş yapar.
- **New table:** Tablonun adını ve sütunlarını sorar, tabloyu oluşturur.
  - **Linked table:** Sütunu başka bir tablonun anahtarına bağlar (foreign key). Bağlı sütuna o tabloda olmayan bir değer yazılamaz, kullanılan satır da silinemez.
- **Delete table:** Onay aldıktan sonra seçilen tabloyu siler.
- **Run SQL:** Yazılan komutları çalıştırır, sonucu veya hatayı gösterir. Birden çok komuttan biri hata verirse hiçbiri uygulanmaz.
  - **Templates:** SELECT, GROUP BY ve JOIN için hazır sorgu kalıpları.
  - **History:** Son 10 sorgu. Tıklanan sorgu kutuya geri yazılır.
  - Sorgunun kaç milisaniye sürdüğü sonucun yanında yazar. Ekranda ilk 500 satır görünür.
  - **Export result:** Sonucu dosyaya aktarır (en çok 100000 satır).
- **Import CSV:** CSV veya TSV dosyasından yeni bir tablo oluşturur. Dosyanın ilk satırı sütun adı olur.
- **Export:** Seçilen tabloyu CSV, TSV veya JSON dosyasına yazar. Önce dosya adını ve biçimi, sonra klasörü sorar. Var olan bir dosyanın üzerine yazmaz.
- **Data sekmesi:** Soldan seçilen tablonun satırlarını 50'şer gösterir ve bütün sütunlarda arama yapar.
- **Sütun adına tıklama:** Tabloyu o sütuna göre sıralar. İlk tıklama artan, ikincisi azalan, üçüncüsü ilk sıradır.
- **Add row:** Seçilen tabloya yeni satır ekler. Her kutunun altında alanın kuralı yazar: zorunlu mu, varsayılan değeri var mı, hangi tabloya bağlı. Sayı alanına yazı girilirse uyarır.
- **Satıra tıklama:** Satırı düzenleme ve silme formunu açar.
- **Save:** Son kayıttan sonra yapılan bütün değişiklikleri dosyaya yazar.
- **Undo:** Son kayıttan sonra yapılan bütün değişiklikleri siler.
- Kaydedilmemiş değişiklik varken çıkmadan veya başka dosyaya geçmeden önce uygulama sorar.
- **Structure sekmesi:** Sütunların adını, türünü, birincil anahtar ve zorunluluk bilgisini, varsayılan değerini ve bağlı olduğu tabloyu gösterir.
  - **Add column:** Tabloya yeni sütun ekler.
  - **Rename table:** Tablonun adını değiştirir.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `main.py` | Uygulamayı başlatır, ekranları birleştirir |
| `veritabani.py` | sqlite3 işlemleri |
| `csv_islemleri.py` | CSV ve TSV okuma, yazma |
| `json_islemleri.py` | JSON yazma |
| `ekranlar/yan_menu.py` | Dosya düğmeleri ve tablo listesi |
| `ekranlar/ozet_ekrani.py` | Karşılama ve özet (Dashboard) ekranı |
| `ekranlar/veri_ekrani.py` | Satırları sayfa sayfa gösterir, arama ve sıralama yapar |
| `ekranlar/tablo.py` | Başlığı sabit duran tabloyu çizer |
| `ekranlar/tablo_formu.py` | Tablo oluşturma formu ve silme onayı |
| `ekranlar/sql_ekrani.py` | SQL yazma ve sonuç ekranı, şablonlar, geçmiş |
| `ekranlar/kayit.py` | Save ve Undo düğmeleri, kaydetme sorusu |
| `ekranlar/csv_ekrani.py` | İçe ve dışa aktarma pencereleri |
| `ekranlar/satir_formu.py` | Satır ekleme, düzenleme ve silme formu |
| `ekranlar/mesaj.py` | Bilgi ve hata mesajlarını gösterir |
| `ekranlar/yapi_ekrani.py` | Sütunların bilgilerini gösterir |
| `ekranlar/yapi_formu.py` | Sütun ekleme ve tablo adını değiştirme formları |
| `renkler.py` | Uygulamanın renkleri, açık ve koyu tema |

## 1. aşama

- [x] Veritabanı dosyası açma ve oluşturma
- [x] Tabloları ve sütunları gösterme
- [x] Verileri görme, arama, ekleme, düzenleme, silme
- [x] Tablo oluşturma ve silme
- [x] SQL çalıştırma ve hatayı gösterme
- [x] Değişiklikleri kaydetme veya geri alma
- [x] CSV içe ve dışa aktarma

## 2. aşama

- [x] Özet ekranı
- [x] Sütuna göre sıralama
- [x] Açık ve koyu tema
- [x] Sorgu süresi, geçmiş, şablonlar ve sonucu dışa aktarma
- [x] Sütun ekleme ve tablo adını değiştirme
- [x] JSON ve TSV dışa aktarma
- [x] Tablolar arası bağ (foreign key) ve sayı alanı kontrolü
