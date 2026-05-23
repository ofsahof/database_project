# SQL Rehberi — Şema ve Sorgular

Bu dosya `db/schema.sql` ve `db/queries.sql` ile birlikte okunmalıdır.

---

## 1. Tablolar ve görevleri

### users, roles, user_roles
- **users:** Kayıt bilgisi, `password_hash` (bcrypt), `is_active`
- **roles:** `admin`, `user` kodları
- **user_roles:** N-N — bir kullanıcı birden fazla role sahip olabilir (pratikte genelde bir)

### anime (merkez varlık)
- Başlık, özet, yıl, puan, popülerlik, `mal_id` (harici API id)
- **Türetilmiş:** `avg_user_rating`, `reviews_count` (trigger ile)
- **Soft delete:** `is_active`
- **FULLTEXT:** başlık/özet araması

### genres, studios + junction
- **anime_genres**, **anime_studios:** çoklu tür ve stüdyo (N-N)

### seasons, anime_seasons, episodes
- Sezon: `(year, season_name)` benzersiz
- Bölüm: `(anime_id, episode_no)` benzersiz — zayıf varlık mantığı

### ratings, reviews, watchlist, watch_history
- **ratings:** kullanıcı başına anime’de tek puan (UNIQUE)
- **reviews:** çoklu yorum
- **watchlist:** durum ENUM + öncelik 1–5
- **watch_history:** bölüm izleme kaydı (API’de var; arayüzde gösterilmiyor)

### ingest_runs, ingest_run_items
- Jikan API çekiminin logu; her anime için insert/update kaydı

### admin_audit_logs
- Admin işlemleri: `old_data` / `new_data` JSON

---

## 2. VIEW’ler

### v_anime_card
Anime + `GROUP_CONCAT` ile tür ve stüdyo string’i. Liste kartları için zengin satır.

### v_popular_anime
`v_anime_card` üzerinden aktif animeler, popülerlik ve puana göre sıralı.  
API: `GET /anime/popular`

### v_user_stats
Kullanıcı başına: kaç puan, ortalama verdiği puan, yorum sayısı, watchlist sayısı.  
API: `GET /me/stats`

---

## 3. TRIGGER’lar

| Trigger | Olay | Etki |
|---------|------|------|
| trg_rating_after_insert/update/delete | ratings değişimi | `anime.avg_user_rating` = AVG(ratings.score) |
| trg_review_after_insert | yeni yorum | `anime.reviews_count += 1` |
| trg_review_after_delete | yorum silme | `reviews_count` azalır (min 0) |

**Neden trigger?** Liste sayfasında her seferinde JOIN + AVG yapmak yerine önbellek (bilinçli denormalizasyon).

---

## 4. FUNCTION: fn_normalized_score

```sql
fn_normalized_score(score, members)
```

Üye sayısı arttıkça ağırlık artar (max 1.0). Popülerlik + puan birleşik sıralama için.  
API stats endpoint’inde örnek TOP 5 sorguda kullanılır.

---

## 5. PROCEDURE: sp_upsert_anime

Parametreler: mal_id, title, synopsis, type, status, year, episodes, score, rank, popularity, members…

- `mal_id` UNIQUE ise yeni INSERT
- Varsa ON DUPLICATE KEY UPDATE

Ingest (`backend/app/ingest.py`) her anime için `CALL sp_upsert_anime(...)` çalıştırır; ardından tür/stüdyo bağları güncellenir.

---

## 6. queries.sql özeti

| # | Konu | Dosyada |
|---|------|---------|
| 1 | SELECT + filtre | Temel liste |
| 2–3 | INNER / LEFT JOIN | Tür, stüdyo |
| 4 | EXISTS | Action türü |
| 5 | GROUP BY + HAVING | Tür sayıları |
| 6 | Alt sorgu | Ortalama üstü puan |
| 7 | VIEW | popular, user_stats |
| 8 | FUNCTION | normalize puan |
| 9 | CTE | Kullanıcı puan özeti |
| 10 | WINDOW | RANK, DENSE_RANK |
| 11 | UNION | Kategori birleştirme |
| 12 | GROUP BY yıl | Yıl analizi |
| 13 | watchlist JOIN | Liste raporu |
| 14 | EXPLAIN | İndeks planı |
| 15 | audit JOIN | Admin log |

Çalıştırma:

```bash
docker exec -it anime_mysql mysql -uanimeapp -panimeapp anime_db
source /docker-entrypoint-initdb.d/...  # veya queries.sql içeriğini yapıştır
```

Host’tan dosya:

```powershell
Get-Content db\queries.sql | docker exec -i anime_mysql mysql -uanimeapp -panimeapp anime_db
```

---

## 7. Backend’deki SQL örnekleri

| Dosya | Örnek SQL |
|-------|-----------|
| auth.py | INSERT users, JOIN roles login |
| anime.py | EXISTS filtre, GROUP_CONCAT alt sorgu |
| user.py | INSERT ON DUPLICATE KEY watchlist/ratings |
| admin.py | INSERT audit_logs, DELETE junction |
| ingest.py | CALL sp_upsert_anime |

---

## 8. Normalizasyon (hoca sorusu)

- Tür ve stüdyo ayrı tabloda → 3NF
- `avg_user_rating` türetilebilir → trigger ile tutarlı önbellek
- Junction tabloları → çoklu değerli nitelikler ayrıldı

---

## 9. İndeks stratejisi

- `idx_anime_type_status`, `idx_anime_year_score` — filtre + sıralama
- `ft_anime_text` — FULLTEXT arama (ileride MATCH AGAINST)
- `idx_reviews_anime`, `idx_history_user` — zaman eksenli sorgular
