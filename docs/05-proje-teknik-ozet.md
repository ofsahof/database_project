# Proje Teknik Özet (Tek Sayfa Referans)

## Proje adı ve amaç

**AnimeDB** — Anime keşif, puanlama, yorum ve izleme listesi. Veritabanı yönetimi dersi kapsamında ilişkisel model + ileri SQL + basit web arayüzü.

---

## Klasör yapısı

```
database_project/
  db/schema.sql      DDL, VIEW, TRIGGER, PROCEDURE, FUNCTION
  db/seed.sql        Örnek kullanıcı, tür, anime
  db/queries.sql     15+ örnek SELECT (sunum/rapor)
  backend/app/       FastAPI + ham SQL
  frontend/src/      React sayfaları
  docs/              Rapor, ER, sunum, rehberler
  docker-compose.yml MySQL + Adminer + backend + frontend
```

---

## Çalıştırma

```bash
docker compose up -d --build
```

| Servis | URL / Port |
|--------|------------|
| Site | http://localhost:5173 |
| API + Swagger | http://localhost:8000/docs |
| Adminer | http://localhost:**8080** (sunucu: `db`) |
| MySQL dış port | localhost:**3307** |

| Kullanıcı | Şifre | Rol |
|-----------|-------|-----|
| admin | Admin123! | Yönetici |
| testuser | User123! | Kullanıcı |

---

## 17 tablo (özet)

| Grup | Tablolar |
|------|----------|
| Kimlik | users, roles, user_roles |
| İçerik | anime, genres, studios, anime_genres, anime_studios, seasons, anime_seasons, episodes |
| Etkileşim | ratings, reviews, watchlist, watch_history |
| Operasyon | ingest_runs, ingest_run_items, admin_audit_logs |

---

## SQL nesneleri (schema.sql)

| Tür | İsimler |
|-----|---------|
| VIEW | v_anime_card, v_popular_anime, v_user_stats |
| TRIGGER | trg_rating_after_insert/update/delete, trg_review_after_insert/delete |
| FUNCTION | fn_normalized_score(score, members) |
| PROCEDURE | sp_upsert_anime(...) |

---

## API endpoint özeti

### Herkese açık
- `GET /anime` — liste, filtre, sayfalama
- `GET /anime/{id}` — detay + tür + stüdyo + yorum + bölüm + sezon
- `GET /anime/meta/genres`, `/meta/studios`, `/meta/stats`
- `GET /anime/popular` — v_popular_anime
- `POST /auth/register`, `POST /auth/login`

### Giriş gerekli (`/me`)
- watchlist, ratings, reviews, stats, history (API’de var)

### Admin
- `/admin/anime` CRUD, genres, studios, episodes, seasons
- `/admin/audit-logs`
- `/admin/ingest` — Jikan + sp_upsert_anime

---

## Backend prensibi

- **ORM yok** — `mysql.connector` + `get_cursor()`
- Her işlem: `with get_cursor(commit=True) as cur:` → `cur.execute("SQL", params)`
- JWT: `Authorization: Bearer <token>`

Dosyalar: `backend/app/routers/*.py`, `database.py`, `security.py`, `deps.py`

---

## Frontend sayfaları

| Yol | Sayfa |
|-----|--------|
| / | Keşfet (liste + filtre) |
| /anime/:id | Detay |
| /login, /register | Giriş / kayıt |
| /watchlist | İzleme listem |
| /admin | Yönetim (sadece admin) |

Türkçe etiketler: `frontend/src/labels.js`

---

## İlişki tipleri (hızlı)

- **N-N:** anime ↔ genres (`anime_genres`), anime ↔ studios, user ↔ roles
- **1-N:** user → reviews, anime → episodes
- **Soft delete:** `anime.is_active = 0`

---

## Sonraki okuma

| Konu | Dosya |
|------|--------|
| SQL detay | docs/06-sql-rehberi.md |
| Backend | docs/07-backend-rehberi.md |
| Frontend | docs/08-frontend-rehberi.md |
| Hoca soruları | docs/09-hoca-sorulari-cevaplar.md |
| Sunum provası | docs/10-calisma-plani.md |
