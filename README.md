# AnimeDB - Veritabani Yonetimi Dersi Projesi

MySQL + FastAPI + React ile gelistirilmis, gelismis filtreleme, kullanici etkilesimi ve admin panelli bir anime sitesi. Proje, veritabani yonetimi dersinde SQL'in neredeyse tum ogelerini pratik etmek icin tasarlandi.

## Ozellikler

### Kullanici Tarafi
- Anime listeleme, sayfalama, detay sayfasi
- Gelismis filtreleme: tur, studyo, format, durum, yil araligi, puan araligi, serbest metin arama
- Siralama: populerlik, puan, uye sayisi, yorum sayisi, tarih
- Kullanici kaydi, giris (JWT)
- Puanlama, yorum yapma, watchlist yonetimi
- Kisisel istatistikler

### Admin Paneli
- Anime ekle / duzenle / pasif yap / geri al / kalici sil
- Tur ve studyo yonetimi
- Jikan API'den tek tikla veri cekme (ingest job)
- Audit log (tum admin islemleri tablolu olarak loglaniyor)

### Veritabani
- 15+ tablo, FK'ler ile normalize edilmis sema
- 1-1, 1-N, N-N iliski tipleri
- VIEW, TRIGGER, STORED PROCEDURE, FUNCTION
- CHECK, UNIQUE, FULLTEXT, composite indexler
- Soft delete, audit log, ingest tracking

## SQL Konu Haritasi
Asagidaki SQL ozellikleri projede aktif olarak kullanilir:

- DDL: `CREATE/ALTER/DROP`, `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `CHECK`, `DEFAULT`, `NOT NULL`
- DML: `INSERT`, `UPDATE`, `DELETE`, `INSERT ... ON DUPLICATE KEY UPDATE`
- JOIN turleri: `INNER`, `LEFT`, self-join
- Aggregate: `COUNT/SUM/AVG/MIN/MAX`, `GROUP BY`, `HAVING`
- Subquery: correlated + non-correlated, `EXISTS`
- CTE: `WITH` ile okunabilir analizler
- Window functions: `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`
- Set: `UNION`
- VIEW (`v_anime_card`, `v_popular_anime`, `v_user_stats`)
- Stored Procedure (`sp_upsert_anime`)
- Stored Function (`fn_normalized_score`)
- Trigger (rating ve review sayaclarini tutar)
- Transaction (admin CRUD + ingest)
- Indexing (composite + fulltext) ve `EXPLAIN`

Ornek sorgular: [`db/queries.sql`](db/queries.sql)

## Klasor Yapisi

```
database_proje/
  docker-compose.yml
  README.md
  main.py                 # Eski, tek dosyalik CSV data fetcher (opsiyonel)
  anime_verileri.csv      # Eski ornek CSV
  db/
    schema.sql            # Tum tablolar, view, trigger, procedure, function
    seed.sql              # Temel roller ve turler
    queries.sql           # 20+ ornek SQL sorgusu
  backend/                # FastAPI + raw SQL
    Dockerfile
    requirements.txt
    .env.example
    app/
      main.py
      config.py
      database.py
      security.py
      schemas.py
      deps.py
      ingest.py
      routers/
        auth.py
        anime.py
        user.py
        admin.py
        ingest.py
  frontend/               # React + Vite
    Dockerfile
    package.json
    vite.config.js
    index.html
    src/
      main.jsx
      App.jsx
      api.js
      styles.css
      pages/
        AnimeList.jsx
        AnimeDetail.jsx
        Login.jsx
        Register.jsx
        Watchlist.jsx
        Admin.jsx
      components/
        FilterPanel.jsx
        AnimeCard.jsx
```

## Calistirma

### Gereksinimler
- Docker Desktop
- Docker Compose v2

### Ilk Kurulum
```bash
docker compose up -d --build
```

Servisler:
- MySQL: `localhost:3307`
- Backend API: <http://localhost:8000> (Swagger: <http://localhost:8000/docs>)
- Frontend: <http://localhost:5173>

Ilk acilista `db/schema.sql` ve `db/seed.sql` otomatik yuklenir. Backend ayaga kalkinca `admin` kullanicisinin varligini garanti altina alir.

### Varsayilan Kullanicilar
| Rol   | Kullanici | Sifre       |
|-------|-----------|-------------|
| Admin | admin     | Admin123!   |

### Ilk Veri Cekme (Ingest)
1. `admin` ile giris yap.
2. Admin paneline git.
3. "Veri Cekme" bolumunden limit (orn. 100) belirle ve "Ingest Calistir" butonuna bas.
4. Jikan API'den 100 anime, tur ve studyo verisi cekilir; tekrar calistirildiginda upsert yapilir.

Alternatif olarak swagger uzerinden `POST /admin/ingest?limit=100` cagrisi yapilabilir.

## Mimariye Kus Bakisi

```
React (Vite)  ->  FastAPI  ->  MySQL 8 (Docker)
                      |
                      +--> Jikan API (ingest)
```

- Backend, SQL'in ders kapsaminda gosterilebilmesi icin bilerek **ORM yerine raw SQL** kullanir (`mysql-connector-python`).
- Trigger'lar, rating/review eklendikce `anime.avg_user_rating` ve `anime.reviews_count` alanlarini otomatik gunceller.
- Ingest islemi, `sp_upsert_anime` stored procedure'u uzerinden calisir; bu sayede upsert mantigi tek bir SQL objesinde toplanir.

## Gelistirme Ipuclari

### Backend'i lokal olarak calistirmak (Docker olmadan)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate     # Windows
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```
> Bu senaryoda `MYSQL_HOST=localhost` ve `MYSQL_PORT=3307` yapmayi unutma.

### Frontend'i lokal olarak calistirmak
```bash
cd frontend
npm install
npm run dev
```

### SQL'i elle calistirmak
MySQL istemcisinden:
```bash
docker exec -it anime_mysql mysql -uanimeapp -panimeapp anime_db
```
Ardindan `db/queries.sql` icindeki ornekleri sira ile calistirabilirsin.

## API Ozeti (secili endpointler)
- `POST /auth/register`, `POST /auth/login`
- `GET  /anime` - filtre + sort + pagination
- `GET  /anime/{id}` - detay + yorumlar
- `GET  /anime/meta/{genres|studios|stats}`
- `GET/POST/DELETE /me/watchlist`
- `POST /me/ratings`, `POST /me/reviews`, `GET /me/stats`
- `POST/PUT/DELETE /admin/anime/...`
- `POST/DELETE /admin/genres/...`, `/admin/studios/...`
- `POST /admin/ingest?limit=N`
- `GET  /admin/audit-logs`

## Notlar
- Production ortami icin `JWT_SECRET` degistirilmeli, CORS sikilastirilmali ve admin parolasi env uzerinden yonetilmelidir.
- `mysql_data` volume'u silinmeden sema degismez; semayi yeniden yuklemek icin `docker compose down -v` kullan.
