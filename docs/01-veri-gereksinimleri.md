# Aşama 1 — Veri Gereksinimleri Dokümanı

**Proje Adı:** AnimeDB — Anime Keşif, Derecelendirme ve İzleme Listesi Platformu
**Ders:** Veritabanı Yönetim Sistemleri
**Teslim Aşaması:** Aşama 1 — Veri Gereksinimleri (%10)
**Son Teslim Tarihi:** 26.04.2026
**Hazırlayanlar:** (Grup üyelerinin ad-soyad ve öğrenci numaraları yazılacak)

---

## 1. Proje Tanımı ve Amaç

AnimeDB; kullanıcıların anime içeriklerini arayabileceği, filtreleyebileceği, puanlayıp yorumlayabileceği ve kişisel bir izleme listesi (watchlist) oluşturabileceği çok kullanıcılı bir web uygulamasıdır. Sistem aynı zamanda yetkili bir yönetici (admin) paneline sahiptir; bu panel üzerinden içerik (CRUD), tür/stüdyo yönetimi, harici API üzerinden veri aktarımı (ingest) ve denetim izleri (audit log) işlemleri yapılabilir.

Bu çalışmanın amacı, gerçek dünyaya uygun bir senaryoyu ilişkisel bir veritabanı üzerinde modellemek; ER modelleme, ilişkisel şema tasarımı, bütünlük kısıtları ve ileri düzey SQL sorgu tekniklerini uçtan uca gösterebilmektir.

Hedeflenen başlıca yetkinlikler:

- Varlık-İlişki (ER) modelleme ve ilişkisel şemaya dönüştürme,
- Birincil anahtar, yabancı anahtar, UNIQUE, CHECK, DEFAULT ve NOT NULL kısıtları,
- Çok tabloya yayılan JOIN (INNER/LEFT/SELF), GROUP BY / HAVING, alt sorgu, CTE, pencere fonksiyonları ve UNION sorguları,
- VIEW, STORED PROCEDURE, FUNCTION, TRIGGER, TRANSACTION, INDEX ve FULLTEXT arama yapılarının uygulamalı kullanımı.

---

## 2. Kapsam

Kapsama dâhil olan temel iş alanları:

1. **Kullanıcı yönetimi** — Kayıt, giriş (JWT tabanlı), rol tabanlı yetkilendirme (admin / standart kullanıcı).
2. **Anime kataloğu** — Başlık, özet, tür, durum, yayın yılı, bölüm sayısı, stüdyo(lar), tür(ler), sezon bilgisi ve bölüm listesi.
3. **Kullanıcı etkileşimi** — Puanlama (1–10), yorum yazma (spoiler bayraklı), izleme listesi (plan_to_watch / watching / completed / dropped / on_hold) ve bölüm bazlı izleme geçmişi.
4. **Arama, filtreleme, sıralama** — Başlıkta tam metin (FULLTEXT) arama; tür, stüdyo, yıl, yayın durumu, tip ve puan aralığına göre filtreleme; popülerlik / skor / yıl / eklenme tarihine göre sıralama.
5. **Yönetici (Admin) işlemleri** — Anime, tür ve stüdyo kayıtları üzerinde CRUD; soft delete; harici API (Jikan) üzerinden veri içe aktarımı; yapılan her yönetici işleminin denetim kaydı.
6. **Analitik / Raporlama** — En popüler animeler, en aktif kullanıcılar, tür bazlı istatistikler, zaman içindeki kullanıcı aktivitesi (pencere fonksiyonları ile).

Kapsam dışında bırakılanlar: video oynatıcı, ödeme sistemi, mesajlaşma, arkadaşlık ağı.

---

## 3. Paydaşlar / Aktörler

| Aktör | Tanım | Temel Yetkileri |
|---|---|---|
| **Ziyaretçi** | Oturum açmamış kullanıcı | Anime listesini görüntüleme, arama, filtreleme |
| **Standart Kullanıcı** | Kayıtlı ve oturum açmış kullanıcı | Puan verme, yorum yazma, izleme listesi ve izleme geçmişi yönetimi |
| **Yönetici (Admin)** | `admin` rolüne sahip kullanıcı | Anime / tür / stüdyo üzerinde CRUD, veri içe aktarımı, denetim kayıtlarını görüntüleme |
| **İçe Aktarım İşi** | Otomatik sistem bileşeni | Jikan API'den toplu veri çekip `sp_upsert_anime` prosedürüyle güncelleme |

---

## 4. Fonksiyonel Gereksinimler

### 4.1 Kullanıcı Yönetimi
- **FR-1.** Sistem; kullanıcı adı, e-posta ve parola ile kayıt işlemini desteklemelidir. Kullanıcı adı ve e-posta benzersiz olmalıdır.
- **FR-2.** Parolalar veritabanında **bcrypt** ile özetlenmiş biçimde saklanmalıdır.
- **FR-3.** Kullanıcı giriş yaptığında sistem **JWT** üretmelidir; korunan uç noktalar bu token ile doğrulanmalıdır.
- **FR-4.** Bir kullanıcıya bir veya birden çok rol atanabilmelidir (`users` ↔ `roles`, N-N).

### 4.2 Anime Kataloğu
- **FR-5.** Her anime için; özgün başlık, İngilizce başlık, özet, tip (TV, Movie, OVA vb.), durum, kaynak, yıl, bölüm sayısı, skor ve popülerlik verisi tutulmalıdır.
- **FR-6.** Bir anime, birden çok stüdyo tarafından üretilmiş olabilir (**N-N**).
- **FR-7.** Bir anime, birden çok türe ait olabilir (**N-N**).
- **FR-8.** Bir anime, bir veya daha fazla sezon dönemine (yıl + sezon adı) atanabilir (**N-N**).
- **FR-9.** Bir anime, bölümlerden (episode) oluşur; bölüm numarası anime içinde benzersizdir (**1-N**).

### 4.3 Kullanıcı Etkileşimi
- **FR-10.** Bir kullanıcı, bir animeye **en fazla bir** puan verebilir; tekrar puanlama mevcut kaydı günceller (UNIQUE(user_id, anime_id)).
- **FR-11.** Puan değeri 1–10 aralığındadır (CHECK kısıtı).
- **FR-12.** Bir kullanıcı, bir animeye birden çok yorum yazabilir; yorum spoiler bayrağı içerebilir.
- **FR-13.** Bir kullanıcının izleme listesinde bir anime **en fazla bir kez** bulunabilir; anime, tanımlı durumlardan birine (plan_to_watch / watching / completed / dropped / on_hold) sahiptir.
- **FR-14.** İzleme önceliği 1–5 arasındadır (CHECK kısıtı).
- **FR-15.** Kullanıcının bölüm bazlı izleme geçmişi kaydedilir; aynı bölüm birden çok kez (farklı zamanlarda) izlenebilir.

### 4.4 Arama, Filtreleme, Sıralama
- **FR-16.** Kullanıcı, başlık üzerinde tam metin arama yapabilmelidir (MATCH ... AGAINST).
- **FR-17.** Sonuçlar; tür, stüdyo, yıl aralığı, tip, durum ve minimum skor kriterlerine göre birlikte filtrelenebilmelidir.
- **FR-18.** Sonuçlar; popülerlik, skor, kullanıcı ortalaması, yıl veya eklenme tarihine göre artan/azalan sıralanabilmelidir.
- **FR-19.** Listeler sayfalama (pagination) ile sunulmalıdır.

### 4.5 Yönetici İşlemleri
- **FR-20.** Yalnızca `admin` rolüne sahip kullanıcılar; anime, tür, stüdyo ve kullanıcı kayıtlarında CRUD yapabilir.
- **FR-21.** Kayıt silme işlemi **soft delete** mantığıyla (`is_active=0`) uygulanmalıdır; böylece puan/yorum bütünlüğü korunur.
- **FR-22.** Yönetici, harici API (Jikan) üzerinden veri içe aktarma işini tetikleyebilir; her iş `ingest_runs` tablosuna; her kalem ise `ingest_run_items` tablosuna kaydedilir.
- **FR-23.** Yöneticinin yaptığı her create/update/delete/restore işlemi `admin_audit_logs` tablosunda önceki ve yeni değer (JSON) ile birlikte saklanır.

### 4.6 Raporlama / Analitik
- **FR-24.** Sistem "en popüler animeler" ve "en aktif kullanıcılar" raporlarını üretebilmelidir.
- **FR-25.** Puan ve yorum sayıları değiştikçe, ilgili animenin `avg_user_rating` ve `reviews_count` alanları **trigger** ile otomatik güncellenir.
- **FR-26.** Tür bazlı ortalama skor, yıla göre çıkan anime sayısı, kullanıcı bazlı istatistikler gibi raporlar VIEW'lar ve pencere fonksiyonlarıyla üretilir.

---

## 5. Veri Varlıkları (Entities)

Sistemde modellenen başlıca varlıklar aşağıda gruplanmıştır. Her varlık için kısa tanım, benzersiz tanımlayıcı (PK) ve temel nitelikler verilmiştir. Ayrıntılı alan listeleri Aşama 2 ER Diyagramı dokümanında ve `db/schema.sql` içindedir.

### 5.1 Çekirdek Varlıklar

| # | Varlık | Açıklama | PK | Öne çıkan nitelikler |
|---|---|---|---|---|
| 1 | **USER (users)** | Sistem kullanıcısı | `id` | username*, email*, password_hash, country, birth_date, is_active, created_at |
| 2 | **ROLE (roles)** | Rol sözlüğü | `id` | code*, name |
| 3 | **ANIME (anime)** | Anime başlığı (ana varlık) | `id` | mal_id*, title, title_english, synopsis, type, status, source, year, episodes_count, score, rank_no, popularity, members, favorites_count, reviews_count, avg_user_rating, is_active |
| 4 | **STUDIO (studios)** | Yapım stüdyosu | `id` | name*, country |
| 5 | **GENRE (genres)** | Tür | `id` | name* |
| 6 | **SEASON (seasons)** | Yayın dönemi | `id` | year, season_name (winter/spring/summer/fall)* |
| 7 | **EPISODE (episodes)** | Bir animenin bölümü (zayıf varlık) | `id` | anime_id, episode_no, title, duration_min, aired_at |

(*) benzersiz (UNIQUE) niteliklerdir.

### 5.2 Etkileşim Varlıkları

| # | Varlık | Açıklama | PK | Temel nitelikler |
|---|---|---|---|---|
| 8 | **RATING (ratings)** | Kullanıcının anime için verdiği puan | `id` | user_id, anime_id, score (1–10), rated_at |
| 9 | **REVIEW (reviews)** | Kullanıcı yorumu | `id` | user_id, anime_id, review_text, spoiler_flag, created_at |
| 10 | **WATCHLIST (watchlist)** | Kullanıcının izleme listesi kaydı | `id` | user_id, anime_id, state (ENUM), priority (1–5), added_at |
| 11 | **WATCH_HISTORY (watch_history)** | Bölüm bazlı izleme geçmişi | `id` | user_id, episode_id, watched_at, progress_sec |

### 5.3 Operasyonel ve Denetim Varlıkları

| # | Varlık | Açıklama | PK | Temel nitelikler |
|---|---|---|---|---|
| 12 | **INGEST_RUN (ingest_runs)** | Bir içe aktarma işinin başlığı | `id` | source_name, started_at, finished_at, status, total_items |
| 13 | **INGEST_RUN_ITEM (ingest_run_items)** | İşin içindeki her kalem | `id` | ingest_run_id, anime_id, action_type, message |
| 14 | **ADMIN_AUDIT_LOG (admin_audit_logs)** | Yönetici işlemlerinin denetim izi | `id` | admin_user_id, entity_name, entity_id, action_type, old_data (JSON), new_data (JSON), created_at |

---

## 6. İlişkiler (Relationships)

Aşağıdaki tabloda ilişkiler; kardinalite ve katılım (total/partial) bilgileriyle birlikte listelenmiştir. Ayrıntılı şekilsel gösterim ER diyagramı dokümanında verilmiştir.

| İlişki | Varlıklar | Kardinalite | Katılım | Açıklama |
|---|---|---|---|---|
| **USER_ROLE** | USER — ROLE | N — N | Kısmi — Tam | `user_roles` birleşim tablosu ile çözülür. |
| **PRODUCED_BY** | ANIME — STUDIO | N — N | Kısmi — Kısmi | `anime_studios` birleşim tablosu. |
| **HAS_GENRE** | ANIME — GENRE | N — N | Kısmi — Tam | `anime_genres` birleşim tablosu. |
| **AIRED_IN** | ANIME — SEASON | N — N | Kısmi — Kısmi | `anime_seasons` birleşim tablosu. Bir animenin birden çok sezona yayılması mümkündür. |
| **HAS_EPISODE** | ANIME — EPISODE | 1 — N | Tam (Episode tarafı) | EPISODE, ANIME'ye zayıf varlık ilişkisiyle bağlıdır (`UNIQUE(anime_id, episode_no)`). |
| **RATES** | USER — ANIME | N — N | Kısmi — Kısmi | `ratings` ilişki tablosuyla çözülür; `UNIQUE(user_id, anime_id)` kısıtı vardır (bir kullanıcı bir animeye en fazla bir puan). |
| **REVIEWS** | USER — ANIME | 1 — N (çoklu) | Kısmi — Kısmi | Bir kullanıcı aynı animeye birden çok yorum yazabilir. |
| **ADDS_TO_WATCHLIST** | USER — ANIME | N — N | Kısmi — Kısmi | `watchlist`; `UNIQUE(user_id, anime_id)`. |
| **WATCHED** | USER — EPISODE | 1 — N (çoklu) | Kısmi — Kısmi | `watch_history`; bir bölüm aynı kullanıcı tarafından birden çok kez izlenebilir. |
| **INGEST_AFFECTS** | INGEST_RUN_ITEM — ANIME | N — 1 | Kısmi — Kısmi | `ON DELETE SET NULL`: anime silinse bile kalem kaydı korunur. |
| **AUDITED_BY** | ADMIN_AUDIT_LOG — USER | N — 1 | Tam — Kısmi | `admin_user_id` FK; hangi yöneticinin işlem yaptığını saklar. |

---

## 7. Kısıtlar, İş Kuralları ve Veri Bütünlüğü

### 7.1 Alan Düzeyi Kısıtlar
- `users.email` için **UNIQUE** ve **CHECK (email LIKE '%@%')**.
- `users.username` için **UNIQUE**.
- `anime.mal_id` için **UNIQUE** (harici API referans tekilliği).
- `anime.score` için **CHECK (score BETWEEN 0 AND 10)**.
- `ratings.score` için **CHECK (score BETWEEN 1 AND 10)**.
- `watchlist.priority` için **CHECK (priority BETWEEN 1 AND 5)**.
- `seasons` için **UNIQUE(year, season_name)**.
- `episodes` için **UNIQUE(anime_id, episode_no)**.
- `anime_genres`, `anime_studios`, `anime_seasons`, `user_roles` bileşik birincil anahtar ile çift kayıt üretilemez.

### 7.2 Referans Bütünlüğü
- Kullanıcı silindiğinde ona ait `ratings`, `reviews`, `watchlist`, `watch_history`, `user_roles` kayıtları **ON DELETE CASCADE** ile silinir.
- Anime silindiğinde bölümler ve N-N bağlantıları **CASCADE** ile kalkar; ancak `ingest_run_items.anime_id` alanı **ON DELETE SET NULL** olarak tanımlıdır (geçmiş içe aktarma kaydı kaybolmaz).
- Yönetici silindiğinde onun ürettiği `admin_audit_logs` kayıtları **CASCADE** ile silinir (alternatif: SET NULL tercih edilebilir).

### 7.3 İş Kuralları (Business Rules)
- **BR-1.** Bir kullanıcı bir animeye yalnızca bir puan verebilir; tekrarlayan puan eski puanı günceller (upsert davranışı uygulama katmanında).
- **BR-2.** Bir yorumun silinmesi, ait olduğu animenin `reviews_count` alanını otomatik olarak azaltır (trigger).
- **BR-3.** Bir puan eklendiğinde/güncellendiğinde/silindiğinde, ait olduğu animenin `avg_user_rating` alanı otomatik yeniden hesaplanır (trigger).
- **BR-4.** "Yayın durumu = airing" olan animelerin `episodes_count` değeri zamanla artabilir; tarihsel tutarlılık için geriye dönük bölüm kayıtları korunmalıdır.
- **BR-5.** İzleme listesinde `state = completed` yapılan bir kaydın, bu animenin en az bir bölümü için izleme geçmişi oluşturulmuş olmalıdır (raporlama düzeyinde doğrulanır).
- **BR-6.** Soft delete uygulanan animeler, standart kullanıcıya listelenmez; yalnızca admin panelinde görünür.
- **BR-7.** Admin panelindeki her create/update/delete/restore işlemi **zorunlu olarak** `admin_audit_logs` kaydı oluşturur.
- **BR-8.** İçe aktarma işlemi, harici API hız limitine uymak için her istek arası bekleme uygular ve her kalemin sonucunu `ingest_run_items.action_type` alanına (`insert` / `update` / `skip` / `error`) yazar.

### 7.4 İndeks ve Performans Gereksinimleri
- `anime.(type, status)`, `anime.(year, score)`, `anime.popularity` üzerinde ikincil indeksler tanımlıdır.
- `anime.(title, title_english, synopsis)` üzerinde **FULLTEXT** indeks tanımlıdır; arama için kullanılır.
- `reviews.(anime_id, created_at)` ve `watch_history.(user_id, watched_at)` üzerinde bileşik indeksler vardır; zaman ekseninde sorgulama performansı için.
- Sayfalama sorgularında `ORDER BY ... LIMIT ... OFFSET ...` kullanılır; listeler `v_anime_card` view'ı üzerinden çekilir.

---

## 8. Fonksiyonel Olmayan Gereksinimler

- **Güvenlik.** Parolalar açık metin tutulmaz; JWT süresi sınırlıdır; SQL enjeksiyonuna karşı parametreli sorgular kullanılır.
- **Tutarlılık.** Kritik yazma işlemleri (admin CRUD, ingest) **transaction** içinde yürütülür; hata durumunda rollback yapılır.
- **Taşınabilirlik.** Tüm sistem Docker Compose ile ayağa kaldırılabilir (MySQL 8, FastAPI, React).
- **Karakter Kümesi.** Veritabanı `utf8mb4_unicode_ci` kolasyonu ile çalışır; Japonca / özel karakter destekler.
- **Ölçeklenebilirlik.** Sayfalama + indeks + VIEW + SP kullanımı sayesinde 10^5 mertebesinde anime ve kullanıcı yükü hedeflenmiştir.
- **Denetlenebilirlik.** Tüm yönetici işlemleri `admin_audit_logs` üzerinden izlenebilirdir.

---

## 9. Örnek Kullanım Senaryoları (Use Cases)

1. **Kayıt ve Giriş** — Kullanıcı kaydolur → giriş yapar → JWT alır.
2. **Keşif** — Kullanıcı "Shounen" türünde, 2015–2020 arası, skoru 8+ olan TV animelerini popülerliğe göre sıralar.
3. **Derecelendirme** — Kullanıcı bir animeye 9 puan verir; trigger, anime ortalamasını günceller.
4. **Yorum** — Kullanıcı spoiler bayraklı bir yorum yazar; anime `reviews_count` trigger ile artar.
5. **Watchlist** — Kullanıcı "watching" durumunda 5 animeyi priority=1 ile kaydeder.
6. **Admin Ingest** — Yönetici, Jikan API üzerinden 100 anime çekilmesini tetikler; `sp_upsert_anime` çağrılır; `ingest_run_items` satırları oluşur.
7. **Admin CRUD** — Yönetici, yanlış girilmiş bir tür kaydını düzeltir; `admin_audit_logs` otomatik olarak eski/yeni değerleri JSON olarak saklar.
8. **İstatistik** — Yönetici ekranında pencere fonksiyonu kullanılarak her tür için en yüksek puanlı ilk 3 anime listelenir.

---

## 10. Varsayımlar ve Sınırlamalar

- Anime ana verisi Jikan (MyAnimeList) API'sinden alınır; ticari bir dağıtım amaçlanmamıştır (akademik kullanım).
- Görsel içerik (poster, banner) kapsam dışıdır; isteğe bağlı bir alan olarak URL saklanabilir.
- Sosyal özellikler (takip etme, mesajlaşma) ilk sürüm kapsamında değildir.
- Çok dillilik (i18n) arayüz tarafında değil, yalnızca veri alanlarında (örn. `title_english`) ele alınır.

---

## 11. Teslim Edilen Çıktılar (Aşama 1)

- Bu doküman (`docs/01-veri-gereksinimleri.md`).
- Ön şema kaynağı: `db/schema.sql` (Aşama 2 ile senkron).
- Örnek sorgu kümesi: `db/queries.sql`.

---

*Bu belge, Aşama 2 ER Diyagramı dokümanı ile birlikte değerlendirilecek şekilde hazırlanmıştır. Aşama 3'te uygulamanın gerçekleştirimi, Aşama 4'te ise proje raporu teslim edilecektir.*
