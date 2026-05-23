---
marp: true
theme: default
paginate: true
size: 16:9
title: AnimeDB - Veritabani Yonetimi Projesi
---

<!-- _class: lead -->

# AnimeDB
## Anime Keşif, Derecelendirme ve İzleme Listesi

**Veritabanı Yönetim Sistemleri — Ders Projesi**

*(Ad Soyad · Öğrenci No)*  
*(Tarih)*

---

## Problem ve Amaç

- Kullanıcılar anime **arayıp filtreleyebilmeli**, **puanlayıp yorum yazabilmeli**, **izleme listesi** tutabilmeli
- Yönetici içerik ve tür/stüdyo yönetebilmeli; harici API’den veri çekebilmeli
- **Asıl hedef:** İlişkisel model, bütünlük kısıtları ve ileri SQL (VIEW, TRIGGER, PROCEDURE, FUNCTION) uçtan uca gösterilsin

**Kapsam dışı:** video oynatıcı, ödeme, sosyal ağ

---

## Sistem Mimarisi

![Mimari](../assets/01-mimari.png)

| Katman | Teknoloji |
|--------|-----------|
| Arayüz | React + Vite (port 5173) |
| API | FastAPI + **ham SQL** (ORM yok) |
| Veritabanı | MySQL 8 (Docker) |
| DB paneli | **Adminer** (port 8080) |

`docker compose up -d` ile site, API, MySQL ve Adminer birlikte kalkar.

---

## ER Modeli ve İlişkiler

![ER diyagram](../er-diagram.png)

- **17 tablo:** kullanıcı/rol, anime, tür, stüdyo, sezon, bölüm, puan, yorum, liste, ingest, audit…
- **N-N:** `anime_genres`, `anime_studios`, `user_roles` (junction)
- **1-N:** anime → episodes, user → reviews
- Detay: `docs/02-er-diyagrami.md`

---

## Şema Tasarımı (DDL)

![Anime tablosu](../assets/03-schema-anime.png)

| Özellik | Örnek |
|---------|--------|
| PK / FK | Tüm tablolarda |
| UNIQUE | `users.email`, `ratings(user_id, anime_id)` |
| CHECK | Puan 0–10, e-posta formatı |
| FULLTEXT | `anime` başlık ve özet araması |
| Soft delete | `anime.is_active` |
| İndeks | Bileşik: `(type, status)`, `(year, score)` |

Kaynak: `db/schema.sql`

---

## İleri SQL Nesneleri

![Trigger listesi](../assets/04-triggers.png)

| Nesne | Ad | Görev |
|-------|-----|--------|
| VIEW | `v_anime_card`, `v_popular_anime`, `v_user_stats` | Okunabilir raporlama |
| TRIGGER | `trg_rating_*`, `trg_review_*` | `avg_user_rating`, `reviews_count` güncelleme |
| FUNCTION | `fn_normalized_score` | Üye sayısına göre normalize puan |
| PROCEDURE | `sp_upsert_anime` | Ingest’te tek noktadan upsert |

---

## Örnek Sorgular

![Sorgu sonucu](../assets/05-sorgu-sonuc.png)

- **JOIN:** anime + tür + stüdyo listesi
- **EXISTS:** türe göre filtre (API’de liste endpoint)
- **GROUP BY / HAVING:** en çok puanlanan animeler
- **CTE / WINDOW:** `db/queries.sql` ve `docs/06-sql-rehberi.md`

Backend’de her endpoint `cur.execute("SELECT ...")` ile doğrudan SQL kullanır.

---

## Canlı Uygulama

![Ana sayfa](../assets/06-ana-sayfa.png)

| Özellik | Açıklama |
|---------|----------|
| Keşfet | Arama, tür/stüdyo filtresi, sayfalama |
| Detay | Puan, yorum, izleme listesine ekleme |
| İzleme listem | Durum: izlenecek / izliyorum / tamamlandı |
| Giriş | JWT; roller: admin / kullanıcı |

Demo: `testuser` / `User123!`

---

## Yönetim ve Veri Aktarımı

![Admin panel](../assets/08-admin.png)

- Anime CRUD, tür/stüdyo ekleme, pasif yap / geri al
- **Ingest:** Jikan API → `CALL sp_upsert_anime` → `ingest_runs` log
- **Audit:** `admin_audit_logs` (JSON eski/yeni değer)

Yönetici: `admin` / `Admin123!`

---

## Sonuç ve Öğrenilenler

**Başarılar**
- Normalize şema (3NF), zengin SQL özellikleri, çalışan full-stack demo

**Sınırlamalar**
- Production güvenlik ayarları (JWT secret, rate limit) basit tutuldu
- `watch_history` şemada var; arayüzde bilinçli olarak gösterilmiyor

**Sorularınız?**

Teşekkürler.

---

## Ek: MySQL Bağlantı Bilgileri

| Alan | Değer |
|------|--------|
| Adminer | http://localhost:8080 |
| Sunucu (giriş) | `db` |
| Kullanıcı | `animeapp` / `animeapp` |
| DB | `anime_db` |

Detay: `docs/03-mysql-panel-tanitim.md`
