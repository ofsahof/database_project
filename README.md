# AnimeDB — Veritabanı Yönetimi Ders Projesi

MySQL seması + FastAPI (ham SQL) + React. Semadaki tablolar uygulamada kullanılır; kod yazımı sade tutulmuştur (`get_cursor` + `cur.execute("SELECT ...")`).

## Hızlı başlangıç

```bash
docker compose up -d --build
```

| Servis | Adres |
|--------|--------|
| Frontend | http://localhost:5173 |
| API | http://localhost:8000/docs |
| **Adminer (MySQL panel)** | **http://localhost:8080** |
| MySQL (dış bağlantı) | localhost:3307 |

**Giriş:** `admin` / `Admin123!` — `testuser` / `User123!`

Seed sıfırlama: `docker compose down -v` sonra tekrar `up`.

---

## Dokümantasyon indeksi

### Ders teslimi (mevcut)
| Dosya | İçerik |
|-------|--------|
| [docs/01-veri-gereksinimleri.md](docs/01-veri-gereksinimleri.md) | Aşama 1 — veri gereksinimleri |
| [docs/02-er-diyagrami.md](docs/02-er-diyagrami.md) | Aşama 2 — ER diyagramı |

### Sunum ve demo
| Dosya | İçerik |
|-------|--------|
| [docs/sunum/AnimeDB-sunum.md](docs/sunum/AnimeDB-sunum.md) | ~10 slayt Marp sunumu (PDF’e export) |
| [docs/assets/README.md](docs/assets/README.md) | Ekran görüntüsü checklist |
| [docs/03-mysql-panel-tanitim.md](docs/03-mysql-panel-tanitim.md) | Adminer web panel + alternatif araçlar |
| [docs/04-demo-senaryosu.md](docs/04-demo-senaryosu.md) | Sunum günü 12 dk akış |

### Teknik hakimiyet
| Dosya | İçerik |
|-------|--------|
| [docs/05-proje-teknik-ozet.md](docs/05-proje-teknik-ozet.md) | Tek sayfa proje özeti |
| [docs/06-sql-rehberi.md](docs/06-sql-rehberi.md) | Tablolar, VIEW, TRIGGER, queries |
| [docs/07-backend-rehberi.md](docs/07-backend-rehberi.md) | FastAPI router’lar ve SQL |
| [docs/08-frontend-rehberi.md](docs/08-frontend-rehberi.md) | React sayfaları ve API |
| [docs/09-hoca-sorulari-cevaplar.md](docs/09-hoca-sorulari-cevaplar.md) | Olası soru-cevaplar |
| [docs/10-calisma-plani.md](docs/10-calisma-plani.md) | 3 günlük çalışma planı |

### Veritabanı dosyaları
| Dosya | İçerik |
|-------|--------|
| [db/schema.sql](db/schema.sql) | DDL, VIEW, TRIGGER, PROCEDURE, FUNCTION |
| [db/seed.sql](db/seed.sql) | Örnek veriler |
| [db/queries.sql](db/queries.sql) | 15 örnek SQL sorgusu |

---

## Marp sunumu PDF

VS Code: **Marp for VS Code** → `docs/sunum/AnimeDB-sunum.md` → Export PDF

```bash
npx @marp-team/marp-cli docs/sunum/AnimeDB-sunum.md --pdf -o docs/sunum/AnimeDB-sunum.pdf
```

Kapak slaytında ad-soyad ve öğrenci numaranızı güncelleyin.

---

## Semadaki tablolar → kullanım

| Tablo / Obje | Kullanım |
|--------------|----------|
| users, roles, user_roles | Kayıt, giriş, admin |
| anime + junction + studios, genres | Liste, detay, admin |
| seasons, episodes | Detay, admin |
| ratings, reviews, watchlist | Kullanıcı etkileşimi |
| watch_history | API (arayüzde yok) |
| ingest_*, admin_audit_logs | Admin, ingest |
| VIEW, TRIGGER, PROCEDURE, FUNCTION | Şema + API |

---

## Klasör yapısı

```
database_project/
  docker-compose.yml
  db/
  backend/app/
  frontend/src/
  docs/
```
