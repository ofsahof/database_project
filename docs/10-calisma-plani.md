# Sunum Öncesi 3 Günlük Çalışma Planı

Her gün ~1–1,5 saat. Amaç: ezber değil, **canlı anlatım**.

---

## Gün 1 — Veritabanı (şema + MySQL panel)

### Okuma (40 dk)
1. [docs/05-proje-teknik-ozet.md](05-proje-teknik-ozet.md) — genel harita
2. [docs/06-sql-rehberi.md](06-sql-rehberi.md) — tablolar, VIEW, TRIGGER
3. [docs/02-er-diyagrami.md](02-er-diyagrami.md) — ilişkiler (en az bölüm 6–7)

### Pratik (30 dk)
1. `docker compose up -d`
2. Adminer aç (`http://localhost:8080`, sunucu `db`, `animeapp`)
3. Sırayla çalıştır: `SHOW TABLES`, `DESCRIBE anime`, `SELECT * FROM v_user_stats`
4. `db/queries.sql` içinden 2, 4, 7 numaralı sorgular

### Kontrol listesi
- [ ] 17 tablo adını gruplar halinde sayabiliyorum
- [ ] TRIGGER’ın ne güncellediğini açıklayabiliyorum
- [ ] sp_upsert_anime’nin ingest’teki rolünü biliyorum

---

## Gün 2 — Backend + canlı site

### Okuma (30 dk)
1. [docs/07-backend-rehberi.md](07-backend-rehberi.md)
2. `backend/app/routers/anime.py` — liste ve detay SQL
3. `backend/app/routers/auth.py` — login JOIN

### Pratik (40 dk)
1. http://localhost:8000/docs — 3 endpoint dene (login, anime list, anime id)
2. Site: keşfet → detay → testuser ile puan/yorum
3. `docker logs anime_backend` — hata var mı bak

### Kontrol listesi
- [ ] ORM olmadığını ve nedenini söyleyebiliyorum
- [ ] JWT + admin ayrımını gösterebiliyorum
- [ ] Bir JOIN örneğini dosya satırı göstererek anlatabiliyorum

---

## Gün 3 — Sunum provası

### Okuma (20 dk)
1. [docs/09-hoca-sorulari-cevaplar.md](09-hoca-sorulari-cevaplar.md)
2. [docs/04-demo-senaryosu.md](04-demo-senaryosu.md)

### Pratik (45 dk)
1. [docs/03-mysql-panel-tanitim.md](03-mysql-panel-tanitim.md) akışını 3 dk’da uygula
2. Site + admin demo 5 dk (04-demo senaryosu)
3. Marp sunum: `docs/sunum/AnimeDB-sunum.md` → PDF export
4. `docs/assets/` — en az 4 ekran görüntüsü ekle (06, 07, 08, 04-triggers)

### Son prova (10 dk)
- Arkadaşa veya kendine sesli anlat: mimari → MySQL → site → admin
- Süre tut: 10–12 dk

### Kontrol listesi
- [ ] Kapak slaytında ad/soyad güncel
- [ ] admin / Admin123! çalışıyor
- [ ] Yedek plan: sadece MySQL + PDF biliyorum

---

## Sunum günü sabah (15 dk)

```powershell
docker compose up -d
curl http://127.0.0.1:8000/health
```

- Adminer giriş (8080, sunucu `db`) test
- Tarayıcı sekmeleri: 5173, 8000/docs, sunum PDF
- Telefon sessize

---

## Öncelik sırası (zaman kısıtlıysa)

1. **Şart:** 06-sql + 03-mysql + demo senaryosu  
2. **Önemli:** 09-hoca-sorulari + Marp sunum  
3. **İyi olur:** 07-backend + ekran görüntüleri  

Başarılar.
