# Sunum Ekran Görüntüleri Checklist

Bu klasöre PNG dosyalarını koyun; Marp sunumunda `../assets/dosya-adi.png` ile kullanılır.

## Zorunlu görseller (8 adet)

| Dosya adı | Ne çekilecek | Hangi slayt |
|-----------|--------------|-------------|
| `01-mimari.png` | Docker + 3 servis diyagramı veya basit şema çizimi | Slayt 3 |
| `02-er-diyagram.png` | `docs/er-diagram.png` kopyası veya Workbench EER | Slayt 4 |
| `03-schema-anime.png` | Adminer: `anime` → Yapı (sütunlar) | Slayt 5 |
| `04-triggers.png` | Adminer SQL: `SHOW TRIGGERS;` sonucu | Slayt 6 |
| `05-sorgu-sonuc.png` | Adminer SQL: JOIN veya VIEW sonucu | Slayt 7 |
| `09-adminer-tables.png` | Adminer sol menü — tüm tablolar | Slayt 3 veya 5 |
| `10-adminer-sql.png` | Adminer SQL komutu ekranı | Slayt 6 veya 7 |
| `06-ana-sayfa.png` | http://localhost:5173 Keşfet sayfası | Slayt 8 |
| `07-detay.png` | Anime detay: puan, yorum, liste butonları | Slayt 8 |
| `08-admin.png` | Yönetim paneli + ingest veya audit log | Slayt 9 |

## İsteğe bağlı

| Dosya adı | Ne çekilecek |
|-----------|--------------|
| `09-workbench-baglanti.png` | MySQL Workbench bağlantı penceresi |
| `10-swagger.png` | http://localhost:8000/docs |
| `11-v_user_stats.png` | `SELECT * FROM v_user_stats;` |
| `12-popular-view.png` | `SELECT * FROM v_popular_anime LIMIT 5;` |

## Çekim ipuçları

- Çözünürlük: en az 1280 px genişlik
- Kişisel veri yoksa sorun yok; yoksa kullanıcı adlarını kırpın
- Karanlık tema tutarlı olsun (sunumda tek stil)
- Dosya yoksa Marp sunumu yine metinle çalışır; görsel satırını yorum satırı yapın

## Hızlı komutlar (demo öncesi)

```powershell
docker compose up -d
# Adminer:  http://localhost:8080  (sunucu: db, animeapp / anime_db)
# Site:     http://localhost:5173
# API:      http://localhost:8000/docs
```
