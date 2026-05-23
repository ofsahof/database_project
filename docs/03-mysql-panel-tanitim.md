# MySQL Panel Tanıtımı (Hoca İçin)

Bu rehber, veritabanını **tarayıcıdan** hocaya göstermeniz içindir. Projede **Adminer** Docker ile birlikte gelir; ekstra program kurmanız gerekmez.

---

## 1. Adminer (önerilen — web arayüz)

### Başlatma

```bash
docker compose up -d
```

Tarayıcı: **http://localhost:8080**

### Giriş ekranı

| Alan | Değer |
|------|--------|
| Sistem | MySQL |
| Sunucu | `db` |
| Kullanıcı | `animeapp` |
| Şifre | `animeapp` |
| Veritabanı | `anime_db` |

**Önemli:** Sunucu alanına `127.0.0.1` yazmayın. Adminer, MySQL konteynerine Docker ağı üzerinden `db` host adıyla bağlanır.

Girişten sonra sol tarafta **anime_db** altında tüm tablolar listelenir.

### Hocaya göstereceğiniz ekranlar

| Adım | Adminer’de | Ne anlatılır |
|------|------------|--------------|
| 1 | Sol menü — tablo listesi | 17 tablo, gruplar (kimlik, içerik, etkileşim, operasyon) |
| 2 | `anime` tablosuna tıkla → **Yapı** | PK, indeksler, CHECK, FULLTEXT, `is_active` |
| 3 | `anime_genres` | N-N junction tablosu |
| 4 | Üst menü → **SQL komutu** | Sorgu çalıştırma |
| 5 | `ratings` veri + sonra `anime` | Trigger etkisi (puan sonrası `avg_user_rating`) |

### Örnek SQL (Adminer → SQL komutu)

```sql
SHOW TABLES;
DESCRIBE anime;
SELECT * FROM v_user_stats LIMIT 5;
SHOW TRIGGERS;
SELECT fn_normalized_score(9.0, 2500000) AS normalized;
SELECT * FROM admin_audit_logs ORDER BY created_at DESC LIMIT 10;
```

VIEW’ler tablo listesinde görünür (`v_user_stats`, `v_popular_anime`, `v_anime_card`).

### Sunum cümlesi

“Uygulamamız React ile çalışıyor; veritabanı yönetimi için de aynı Docker ortamında Adminer web paneli var — phpMyAdmin benzeri, tarayıcıdan erişiliyor.”

---

## 2. Doğrudan MySQL bağlantısı (isteğe bağlı)

Workbench, DBeaver veya başka bir istemci için **bilgisayarınızdan** dış port:

| Alan | Değer |
|------|--------|
| Host | `127.0.0.1` |
| Port | `3307` |
| Veritabanı | `anime_db` |
| Kullanıcı | `animeapp` |
| Şifre | `animeapp` |

Konteyner: `anime_mysql`

**DBeaver:** ER diyagramı için tablolara sağ tık → View Diagram.

---

## 3. Komut satırı (yedek)

```powershell
docker exec -it anime_mysql mysql -uanimeapp -panimeapp anime_db
```

---

## 4. Tablo grupları (anlatım sırası)

1. **Kimlik:** `users`, `roles`, `user_roles`
2. **İçerik:** `anime`, `genres`, `studios`, `anime_genres`, `anime_studios`, `seasons`, `anime_seasons`, `episodes`
3. **Etkileşim:** `ratings`, `reviews`, `watchlist`, `watch_history`
4. **Operasyon:** `ingest_runs`, `ingest_run_items`, `admin_audit_logs`

---

## 5. Trigger demo (Adminer SQL sekmesi)

```sql
SELECT id, title, avg_user_rating FROM anime WHERE id = 1;

INSERT INTO ratings (user_id, anime_id, score)
VALUES (2, 1, 9)
ON DUPLICATE KEY UPDATE score = 9;

SELECT id, title, avg_user_rating FROM anime WHERE id = 1;
```

---

## 6. Procedure demo

```sql
CALL sp_upsert_anime(
    99999, 'Demo Anime', 'Demo', 'Ozet', 'TV', 'Finished Airing', 'Manga',
    2024, 12, 8.0, 1, 50, 1000
);
SELECT id, title, mal_id FROM anime WHERE mal_id = 99999;
```

---

## 7. Sık sorunlar

| Sorun | Çözüm |
|-------|--------|
| 8080 açılmıyor | `docker ps` → `anime_adminer` çalışıyor mu? `docker compose up -d` |
| Login hatası | Sunucu: `db`, kullanıcı/şifre: `animeapp`, veritabanı: `anime_db` |
| Tablo yok | `docker compose down -v` sonra yeniden `up` (seed + schema) |
| Uygulama girişi | Ayrı: `admin` / `Admin123!` (site 5173) |

---

## 8. Adminer sınırları

- TRIGGER/PROCEDURE **kod düzenleme** Workbench kadar detaylı değil; **göstermek ve SQL çalıştırmak** için yeterli
- ER diyagramı: [docs/er-diagram.png](er-diagram.png) veya DBeaver

Demo akışı: [docs/04-demo-senaryosu.md](04-demo-senaryosu.md)
