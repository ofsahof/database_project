# Backend Rehberi (FastAPI + Ham SQL)

## Genel akış

```
HTTP isteği → Router → get_cursor() → MySQL → JSON cevap
```

ORM yok. Pydantic sadece JSON gövde doğrulama (`schemas.py`).

---

## database.py — get_cursor

```python
with get_cursor(commit=True) as cur:
    cur.execute("INSERT INTO ...", (param1, param2))
```

- `dictionary=True` → satırlar `{"id": 1, "title": "..."}` dict
- `commit=True` → yazma işlemlerinde commit; hata olursa rollback
- `connection_timeout=10` → takılı bağlantı engeli

---

## security.py ve deps.py

| Fonksiyon | Görev |
|-----------|--------|
| hash_password | bcrypt ile şifre hash |
| verify_password | giriş kontrolü |
| create_access_token | JWT üret |
| decode_access_token | JWT oku |
| get_current_user | Bearer token → users + is_admin |
| require_admin | is_admin değilse 403 |

Login SQL (`auth.py`):

```sql
SELECT u.id, u.username, u.password_hash, u.is_active,
       MAX(CASE WHEN r.code = 'admin' THEN 1 ELSE 0 END) AS is_admin
FROM users u
LEFT JOIN user_roles ur ON ur.user_id = u.id
LEFT JOIN roles r ON r.id = ur.role_id
WHERE u.username = %s
GROUP BY u.id
```

---

## Router dosyaları

### auth.py — `/auth`
- `POST /register` — INSERT users + user_roles (user)
- `POST /login` — şifre doğrula → JWT

### anime.py — `/anime`
- `GET /anime` — dinamik WHERE + EXISTS (tür/stüdyo) + sayfalama
- `GET /anime/{id}` — çoklu SELECT: genres, studios, reviews, episodes, seasons
- `GET /anime/meta/*` — genres, studios, stats (fn_normalized_score)
- `GET /anime/popular` — `SELECT * FROM v_popular_anime`

Liste sorgusu özeti: `WHERE` parçaları Python’da birleştirilir; değerler `%s` ile parametreli (SQL injection koruması).

### user.py — `/me`
- watchlist: INSERT ON DUPLICATE KEY UPDATE
- ratings: aynı
- reviews: INSERT
- stats: `SELECT * FROM v_user_stats`
- history: JOIN episodes + anime (arayüz kullanmıyor)

### admin.py — `/admin`
- Anime CRUD + `_set_genres` / `_set_studios`
- `_audit` → INSERT admin_audit_logs
- genres/studios/episodes/seasons endpoint’leri
- Soft delete: `UPDATE is_active=0`; hard: `DELETE`

### ingest.py router + ingest.py modül
- `POST /admin/ingest?limit=N`
- `CALL sp_upsert_anime(...)` döngü içinde
- ingest_runs / ingest_run_items güncelleme

---

## main.py

- CORS açık (geliştirme)
- Startup: MySQL hazır olana kadar bekler; seed şifrelerini düzeltir (`_fix_seed_passwords`)
- `GET /health` — DB ping

---

## Ortam değişkenleri (docker-compose)

```
MYSQL_HOST=db
MYSQL_USER=animeapp
MYSQL_PASSWORD=animeapp
MYSQL_DATABASE=anime_db
JWT_SECRET=...
```

---

## Hata kodları

| Kod | Anlam |
|-----|--------|
| 401 | Token yok/geçersiz, yanlış şifre |
| 403 | Admin değil |
| 404 | Anime/bölüm bulunamadı |
| 400 | Kayıt çakışması (username/email) |

---

## Sunumda gösterebileceğiniz dosya

1. `backend/app/routers/anime.py` — EXISTS ve GROUP_CONCAT
2. `backend/app/routers/auth.py` — JOIN ile rol
3. `backend/app/ingest.py` — CALL sp_upsert_anime
4. http://localhost:8000/docs — canlı endpoint denemesi
