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
- **Tablolar:** Soldan bir tablo seçince sütun adları, türleri ve birincil anahtarı sağda görünür.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `main.py` | Uygulamayı başlatır, ekranları birleştirir |
| `veritabani.py` | sqlite3 işlemleri |
| `ekranlar/yan_menu.py` | Dosya düğmeleri ve tablo listesi |
| `ekranlar/yapi_ekrani.py` | Sütunları gösterir |
| `renkler.py` | Uygulamanın renkleri |

## 1. aşama

- [x] Veritabanı dosyası açma ve oluşturma
- [x] Tabloları ve sütunları gösterme
- [ ] Verileri görme, arama, ekleme, düzenleme, silme
- [ ] Tablo oluşturma ve silme
- [ ] SQL çalıştırma ve hatayı gösterme
- [ ] Değişiklikleri kaydetme veya geri alma
- [ ] CSV içe ve dışa aktarma
