# Frontend Rehberi (React + Vite)

## Yapı

```
frontend/src/
  App.jsx           Navbar + routing
  api.js            fetch ile API çağrıları
  labels.js         DB İngilizce değer → Türkçe arayüz
  pages/            Sayfa bileşenleri
  components/       AnimeCard, FilterPanel
  styles.css        Görünüm
```

ORM veya state kütüphanesi yok; sadece `useState` + `useEffect`.

---

## api.js

- `API_BASE`: `VITE_API_URL` veya `http://localhost:8000`
- Token: `localStorage` → `Authorization: Bearer ...`
- `setAuth` / `clearAuth` / `currentUser`

İzleme geçmişi API fonksiyonları kaldırıldı (arayüzde yok).

---

## Sayfalar

| Dosya | Rota | Görev |
|-------|------|--------|
| AnimeList.jsx | / | Filtre + kart grid + sayfalama |
| AnimeDetail.jsx | /anime/:id | Detay, puan, yorum, listeye ekle |
| Login.jsx | /login | Giriş |
| Register.jsx | /register | Kayıt |
| Watchlist.jsx | /watchlist | Liste + istatistik (v_user_stats) |
| Admin.jsx | /admin | Ingest, CRUD, audit (sadece admin) |

---

## labels.js

Veritabanından gelen ENUM/string değerler ekranda Türkçe:

- `plan_to_watch` → İzlenecek
- `Finished Airing` → Yayın tamamlandı
- `Action` → Aksiyon
- `create` → Oluşturma (audit)

Yeni tür eklenirse `turAdi` sözlüğüne ekleme veya ham isim gösterilir.

---

## Kullanıcı akışı (demo)

1. Keşfet → anime kartına tıkla
2. Giriş yap (testuser)
3. Puanla / yorum / izleme listesi butonları
4. İzleme listem sayfası
5. Çıkış → admin giriş → Yönetim

---

## Admin sayfası bölümleri

1. **Veri çekme** — Jikan ingest limit
2. **Anime formu** — ekle/düzenle, çoklu tür/stüdyo seçimi
3. **Kayıtlar tablosu** — pasif yap / geri al
4. **Tür ve stüdyo** — hızlı ekleme
5. **İşlem kayıtları** — audit log tablosu

---

## Docker notu

Frontend konteyneri `localhost:8000`’e istek atar (tarayıcı makinenizden). `VITE_API_URL` docker-compose’ta ayarlı.

---

## Geliştirme (lokal)

```bash
cd frontend
npm install
npm run dev
```

API’nin 8000’de çalışması gerekir.
