# Gemini ile Güzel ER Diyagramı Çizdirme — Adım Adım Rehber

Kroki/Mermaid çıktısı ders teslimi için yeterince güzel değilse, bu belgedeki yollardan birini kullanabilirsiniz. **Önerilen sıra** (en iyi → yedek):

1. **YÖNTEM 1 — dbdiagram.io (Gemini'a gerek yok, 30 saniyede teslimat kalitesi)**
2. **YÖNTEM 2 — Gemini'a Mermaid/PlantUML kaynağı ürettirip mermaid.live'da render etmek** (metin %100 doğru, güzel çıktı)
3. **YÖNTEM 3 — Gemini'ın görsel üretimi ile doğrudan resim çizdirmek** (estetik, ama metin bozulabilir — sadece görsel destek için)
4. **YÖNTEM 4 — draw.io (diagrams.net) ile Gemini'a yardım ettirerek manuel çizmek** (tam kontrol)

---

## YÖNTEM 1 — dbdiagram.io (EN HIZLI ve GÜZEL)

> Not: Bu yöntemde Gemini'a hiç ihtiyacınız yok. Ders jürisinin beklediği "temiz ER" tam olarak böyle görünür.

**Adımlar:**
1. Tarayıcıda [https://dbdiagram.io/d](https://dbdiagram.io/d) adresini açın (ücretsiz, kayıt gerekmez).
2. Sol paneldeki örnek DBML kodunu **tamamen silin**.
3. Proje içindeki `docs/er-diagram.dbml` dosyasının **tamamını** kopyalayıp sol panele yapıştırın.
4. Sağ tarafta diyagram otomatik çizilir. Kutuları sürükleyerek düzeni isterseniz iyileştirebilirsiniz.
5. Sağ üstten **Export → PNG / PDF / SVG** seçerek teslim dosyanızı indirin.

**Neden bu en iyi?**
- Profesyonel ER diyagramı görünümü (ders jürilerinin alıştığı stil).
- PK/FK, UNIQUE, index işaretleri net.
- İlişki çizgileri çakışmaz, düzen editörde elle düzeltilebilir.
- PDF/PNG/SVG dışa aktarım tek tık.

---

## YÖNTEM 2 — Gemini'a Mermaid / PlantUML Ürettirmek (ÖNERİLEN GEMINI YOLU)

Gemini'a doğrudan "diyagram resmi çiz" demek yerine **diyagramın kaynak kodunu (Mermaid / PlantUML / Graphviz DOT) yazmasını** isteyin. Sonra bu kaynağı mermaid.live veya plantuml.com gibi servislerde render edip PNG/SVG alın. Metin %100 doğru olur.

### Nereye yazacağınız?
- [https://aistudio.google.com](https://aistudio.google.com) → Gemini 2.5 Pro modelini seçin (ücretsiz) **veya**
- [https://gemini.google.com](https://gemini.google.com) → "2.5 Pro" modunu seçin, isterseniz **Canvas** aracını açın.

### Gemini'a yapıştıracağınız hazır prompt (Türkçe):

```
Aşağıda MySQL 8 üzerinde kurulmuş bir "Anime Sitesi" veritabanının tablo
şeması ve yabancı anahtar ilişkileri verilmiştir. Bu şemaya uygun,
ders teslimi için uygun kalitede bir ER diyagramını MERMAID erDiagram
sözdiziminde tek blok halinde üret. Şu kurallara uy:

1) Her tablo için birincil anahtarı (PK) ve yabancı anahtarları (FK)
   mutlaka işaretle.
2) UNIQUE kısıtları not olarak ekle.
3) Kardinaliteleri doğru yaz:
   - USER--USER_ROLE: 1..N
   - ROLE--USER_ROLE: 1..N
   - ANIME--EPISODE: 1..N (zayıf varlık)
   - ANIME--RATING, ANIME--REVIEW, ANIME--WATCHLIST: 1..N
   - USER--RATING, USER--REVIEW, USER--WATCHLIST, USER--WATCH_HISTORY: 1..N
   - EPISODE--WATCH_HISTORY: 1..N
   - ANIME--{STUDIO,GENRE,SEASON}: birleşim tabloları ile N..N
   - INGEST_RUN--INGEST_RUN_ITEM: 1..N
   - USER--ADMIN_AUDIT_LOG: 1..N
4) Diyagramı mümkün olduğunca okunaklı, çakışmasız düzen için
   tema `base`, primaryColor `#f5f7ff`, lineColor `#3b5bdb`
   init ayarlarıyla üret.
5) Türkçe karakter kullanma (Mermaid bazı terminallerde hata verebilir);
   ilişki etiketlerinde sadece ASCII kullan (orn: "puanlar", "yazar").
6) Çıktı SADECE tek bir ```mermaid``` kod bloğu olsun, ek açıklama yazma.

ŞEMA (sütunlar: tablo, alan, tip, kısıt):

[BURAYA AŞAĞIDAKİ "ŞEMA ÖZETİ" BÖLÜMÜNÜ YAPIŞTIR]

YABANCI ANAHTARLAR (child.kolon -> parent.kolon):

[BURAYA AŞAĞIDAKİ "FK LİSTESİ" BÖLÜMÜNÜ YAPIŞTIR]
```

### Sonra ne yapacaksın?
1. Gemini'ın ürettiği ```mermaid ... ``` bloğunu kopyala.
2. [https://mermaid.live](https://mermaid.live) adresine yapıştır.
3. Sağdaki **Actions → PNG** veya **SVG** düğmesiyle indir.
4. Beğenmezsen Gemini'a şunu söyle:
   > "Diyagram fazla sıkışık. Tabloları sol-sağ hizalı 4 satıra yay. İlişki çizgileri birbirini kesmesin. `flowchart LR` düzenine uygun grupla."

---

## YÖNTEM 3 — Gemini'ın Görsel Üretimi (Uyarılı)

Gemini, Imagen modelleri ile doğrudan resim üretebilir. Ancak **ER diyagramlarında tablo isimleri/alan adları sıklıkla yanlış yazılır** — teslim edilen belgede metin hatası olması kötü görünür. Sadece rapor kapağı / sunum görseli olarak kullanın, ana teslim görseli olarak KULLANMAYIN.

**Prompt örneği (İngilizce, görsel modeli için daha iyi):**

```
A clean, professional entity-relationship diagram for an anime database
in a modern minimal style, navy-blue and white color palette, soft drop
shadows, white background, flat design. Show 17 rectangular entity boxes
connected with labeled lines. Style similar to dbdiagram.io or Lucidchart
output. The top-center entity is ANIME, connected to RATING, REVIEW,
WATCHLIST (on the left, user interaction) and to STUDIO, GENRE, SEASON
(on the right, via junction tables). USER entity is on the far left,
connected to RATING, REVIEW, WATCHLIST, USER_ROLE. Crow's foot notation.
No cartoon style. Infographic quality. 16:9 aspect ratio.
```

---

## YÖNTEM 4 — draw.io (diagrams.net) + Gemini Yardımcı

Tam kontrol istiyorsanız:
1. [https://app.diagrams.net](https://app.diagrams.net) → "Blank Diagram".
2. Sol panelden **Software → Entity Relation** şablonlarını sürükleyin.
3. Gemini'a şunu sorun:
   > "Aşağıdaki şemaya göre, draw.io için kutu konumlarını (x,y koordinat) öner. 17 tablo var; en önemli 'ANIME' merkezde, junction tablolar etrafında, kullanıcı etkileşim tabloları sol altta, admin tabloları sağ üstte olsun."

---

## ŞEMA ÖZETİ (Gemini'a yapıştırılacak)

```
users(id PK, username UNIQUE, email UNIQUE, password_hash, country,
      birth_date, is_active, created_at)
roles(id PK, code UNIQUE, name)
user_roles(user_id PK+FK->users.id, role_id PK+FK->roles.id)

anime(id PK, mal_id UNIQUE, title, title_english, synopsis, type, status,
      source, year, episodes_count, score CHECK 0-10, rank_no, popularity,
      members, favorites_count, reviews_count, avg_user_rating, is_active,
      created_at, updated_at)   -- FULLTEXT(title,title_english,synopsis)
studios(id PK, name UNIQUE, country)
genres(id PK, name UNIQUE)
anime_studios(anime_id PK+FK, studio_id PK+FK)        -- N:N
anime_genres(anime_id PK+FK, genre_id PK+FK)          -- N:N
seasons(id PK, year, season_name ENUM, UNIQUE(year,season_name))
anime_seasons(anime_id PK+FK, season_id PK+FK)        -- N:N
episodes(id PK, anime_id FK, episode_no, title, duration_min, aired_at,
         UNIQUE(anime_id,episode_no))                 -- zayif varlik

ratings(id PK, user_id FK, anime_id FK, score CHECK 1-10, rated_at,
        UNIQUE(user_id,anime_id))
reviews(id PK, user_id FK, anime_id FK, review_text, spoiler_flag, created_at)
watchlist(id PK, user_id FK, anime_id FK, state ENUM, priority CHECK 1-5,
          added_at, UNIQUE(user_id,anime_id))
watch_history(id BIGINT PK, user_id FK, episode_id FK, watched_at, progress_sec)

ingest_runs(id PK, source_name, started_at, finished_at,
            status ENUM(running,success,failed), total_items)
ingest_run_items(id PK, ingest_run_id FK, anime_id FK NULL,
                 action_type ENUM(insert,update,skip,error), message)
admin_audit_logs(id BIGINT PK, admin_user_id FK, entity_name, entity_id,
                 action_type ENUM(create,update,delete,restore),
                 old_data JSON, new_data JSON, created_at)
```

## FK LİSTESİ (Gemini'a yapıştırılacak)

```
user_roles.user_id        -> users.id            (CASCADE)
user_roles.role_id        -> roles.id            (CASCADE)
anime_studios.anime_id    -> anime.id            (CASCADE)
anime_studios.studio_id   -> studios.id          (CASCADE)
anime_genres.anime_id     -> anime.id            (CASCADE)
anime_genres.genre_id     -> genres.id           (CASCADE)
anime_seasons.anime_id    -> anime.id            (CASCADE)
anime_seasons.season_id   -> seasons.id          (CASCADE)
episodes.anime_id         -> anime.id            (CASCADE)
ratings.user_id           -> users.id            (CASCADE)
ratings.anime_id          -> anime.id            (CASCADE)
reviews.user_id           -> users.id            (CASCADE)
reviews.anime_id          -> anime.id            (CASCADE)
watchlist.user_id         -> users.id            (CASCADE)
watchlist.anime_id        -> anime.id            (CASCADE)
watch_history.user_id     -> users.id            (CASCADE)
watch_history.episode_id  -> episodes.id         (CASCADE)
ingest_run_items.ingest_run_id -> ingest_runs.id (CASCADE)
ingest_run_items.anime_id -> anime.id            (SET NULL)
admin_audit_logs.admin_user_id -> users.id       (CASCADE)
```

---

## Hızlı Karar Tablosu

| İhtiyaç | Yöntem | Süre | Kalite |
|---|---|---|---|
| Ders teslimi için tek bir güzel PNG/PDF | **dbdiagram.io (Y1)** | 30 sn | Çok yüksek |
| Mermaid kaynağını koruyup elle düzeltmek | Y2 (Gemini → mermaid.live) | 2-3 dk | Yüksek |
| Sunum kapağı için şık bir görsel | Y3 (Gemini Imagen) | 1 dk | Estetik (metin riskli) |
| Tam elle kontrol | Y4 (draw.io) | 15-20 dk | İstediğin gibi |

> **Tavsiyem:** Aşama 2 teslimi için **Yöntem 1 (dbdiagram.io)** çıktısını ana görsel, `docs/er-diagram.svg`'yi yedek olarak raporun ekine koyun.
