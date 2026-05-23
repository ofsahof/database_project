# Sunum Günü Demo Senaryosu (~12 dakika)

Hedef kitle: Veritabanı yönetimi dersi hocası.  
Ön hazırlık: `docker compose up -d`, tarayıcı sekmeleri: **Adminer (8080)**, site (5173), sunum PDF.

---

## Zaman planı

| Dakika | Bölüm | Ne yapılır |
|--------|--------|------------|
| 0–1 | Giriş | Proje adı, amaç, mimari (1 slayt) |
| 1–4 | **MySQL panel** | Adminer (8080): tablolar, SQL, VIEW, TRIGGER |
| 4–8 | **Web uygulaması** | Keşfet → detay → puan/yorum → izleme listesi |
| 8–10 | **Admin** | Giriş admin → ingest veya audit log |
| 10–12 | Kapanış | Öğrenilenler + sorular |

---

## Bölüm A — MySQL Adminer (3–4 dk)

URL: **http://localhost:8080** — Giriş: Sunucu `db`, kullanıcı `animeapp`, veritabanı `anime_db`

1. Sol menü — “17 tablo, normalize yapı” (grupları söyle)
2. `anime` → **Yapı** — FULLTEXT, CHECK, `is_active`
3. `anime_genres` — “N-N junction”
4. **SQL komutu** → `SELECT * FROM v_user_stats LIMIT 3;`
5. `SHOW TRIGGERS;` — puan/yorum trigger’ları
6. `SELECT fn_normalized_score(8.7, 1000000);`
7. `admin_audit_logs` tablosu — son kayıtlar

**Cümle kalıbı:** “Veritabanı paneli de Docker’da; uygulama ORM kullanmıyor, SQL router dosyalarında.”

Yedek: Workbench (`127.0.0.1:3307`) veya `docker exec` — bkz. `docs/03-mysql-panel-tanitim.md`

---

## Bölüm B — Site (4 dk)

URL: http://localhost:5173

1. **Keşfet** — arama, tür filtresi, sıralama (arka planda `EXISTS` + `JOIN` SQL)
2. Bir anime **detay** — türler, stüdyolar, bölüm listesi (varsa)
3. **Giriş:** `testuser` / `User123!`
4. Puan ver → sayfayı yenile → ortalama değişimi (trigger etkisi, kısaca)
5. Kısa yorum ekle
6. **İzleme listem** — “İzlenecek” veya “İzliyorum” ekle

**Atlanacak:** İzleme geçmişi arayüzde yok (şemada `watch_history` var, API hazır).

---

## Bölüm C — Admin (2 dk)

1. Çıkış → **Giriş:** `admin` / `Admin123!`
2. **Yönetim** menüsü
3. Kısa: mevcut anime listesi veya “Veri çekme” ile ingest (limit 10–20, ağ yavaşsa önceden çekilmiş veriyle göster)
4. **İşlem kayıtları** tablosu — audit log

İsteğe bağlı: http://localhost:8000/docs — Swagger, bir endpoint SQL’e bağlanır.

---

## Yedek plan (bir şey bozulursa)

| Sorun | Yedek |
|-------|--------|
| Site açılmıyor | Sadece Adminer (8080) + `docs/sunum` PDF |
| Ingest timeout | Önceden dolu `anime` tablosunu `SELECT` ile göster |
| Admin giriş 401 | `docker restart anime_backend`; `admin` / `Admin123!` |
| Workbench bağlanmıyor | `docker exec -it anime_mysql mysql ...` |

---

## Sunum öncesi checklist (30 dk önce)

- [ ] `docker compose ps` — 3 servis Up
- [ ] http://localhost:8000/health → `{"status":"ok"}`
- [ ] http://localhost:5173 açılıyor
- [ ] http://localhost:8080 Adminer giriş OK (sunucu: `db`)
- [ ] `docs/assets/` görselleri yüklü (veya slaytta görsel satırları yorumlu)
- [ ] Marp PDF export hazır (`docs/sunum/AnimeDB-sunum.md`)
- [ ] `docs/09-hoca-sorulari-cevaplar.md` bir kez okundu

---

## PDF sunum üretme

VS Code: **Marp for VS Code** → `docs/sunum/AnimeDB-sunum.md` → Export PDF

veya:

```bash
npx @marp-team/marp-cli docs/sunum/AnimeDB-sunum.md --pdf -o docs/sunum/AnimeDB-sunum.pdf
```

Kapak slaytındaki *(Ad Soyad)* satırını düzenlemeyi unutmayın.
