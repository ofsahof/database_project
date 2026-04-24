# Aşama 2 — Varlık-İlişki (ER) Diyagramı Dokümanı

**Proje Adı:** AnimeDB — Anime Keşif, Derecelendirme ve İzleme Listesi Platformu
**Ders:** Veritabanı Yönetim Sistemleri
**Teslim Aşaması:** Aşama 2 — ER Diyagramı (%20)
**Son Teslim Tarihi:** 26.04.2026
**Hazırlayanlar:** (Grup üyelerinin ad-soyad ve öğrenci numaraları yazılacak)

---

## 1. Amaç

Bu doküman, Aşama 1 Veri Gereksinimleri çalışmasında tanımlanan varlık ve ilişkileri Varlık-İlişki (ER) modeliyle görselleştirir. Diyagram; (a) kavramsal (Chen / UML) gösterim, (b) ilişkisel uygulamaya geçirilmiş (Crow's Foot) gösterim ve (c) her varlığın nitelik listesi olarak üç bölümden oluşur. Ayrıca ikili (binary) ilişkilerin kardinalite ve katılım kısıtları ayrı bir tabloda sunulmuştur.

---

## 1.1 Render Edilmiş ER Diyagramı (Genel Görünüm)

Aşağıdaki görsel, bu dokümandaki Mermaid kaynağından (`docs/er-diagram.mmd`) Kroki.io üzerinden otomatik render edilmiş halidir. Yüksek çözünürlüklü PNG ve vektörel SVG çıktıları da `docs/` klasöründe yer alır.

![AnimeDB ER Diyagramı](er-diagram.png)

> Vektörel (yakınlaştırılabilir) sürüm için: [`er-diagram.svg`](er-diagram.svg)
> Yeniden üretmek için: `python scripts/render_er.py`

---

## 2. Gösterim Notasyonu

Diyagramlar **Mermaid `erDiagram`** sözdizimi ile verilmiştir (Crow's Foot türevi). Kardinalite sembolleri aşağıdaki gibi okunmalıdır:

| Sembol | Anlam |
|---|---|
| `||` | Tam olarak bir (zorunlu) |
| `o|` | En fazla bir (0 veya 1) |
| `|{` | En az bir (1 veya daha fazla) |
| `o{` | Sıfır veya daha fazla |

Örnek: `USER ||--o{ RATING` → bir USER **sıfır veya daha fazla** RATING verir; bir RATING **tam olarak bir** USER'a aittir.

---

## 3. Kavramsal ER Diyagramı (Üst Seviye)

Aşağıdaki diyagram, çok-çoklu (N-N) ilişkileri doğrudan ilişki kutucuğu olarak göstermeyip, uygulamaya yönelik birleşim (junction) tablolarına çözmüştür.

```mermaid
erDiagram
    USER           ||--o{ USER_ROLE        : "atanir"
    ROLE           ||--o{ USER_ROLE        : "atanir"

    ANIME          ||--o{ ANIME_GENRE      : "kategorize edilir"
    GENRE          ||--o{ ANIME_GENRE      : "kategorize edilir"

    ANIME          ||--o{ ANIME_STUDIO     : "uretilir"
    STUDIO         ||--o{ ANIME_STUDIO     : "uretir"

    ANIME          ||--o{ ANIME_SEASON     : "yayinlanir"
    SEASON         ||--o{ ANIME_SEASON     : "ait olur"

    ANIME          ||--o{ EPISODE          : "sahiptir"

    USER           ||--o{ RATING           : "puanlar"
    ANIME          ||--o{ RATING           : "puan alir"

    USER           ||--o{ REVIEW           : "yazar"
    ANIME          ||--o{ REVIEW           : "yorum alir"

    USER           ||--o{ WATCHLIST        : "ekler"
    ANIME          ||--o{ WATCHLIST        : "listelenir"

    USER           ||--o{ WATCH_HISTORY    : "izler"
    EPISODE        ||--o{ WATCH_HISTORY    : "izlenir"

    INGEST_RUN     ||--o{ INGEST_RUN_ITEM  : "icerir"
    ANIME          |o--o{ INGEST_RUN_ITEM  : "etkilenir"

    USER           ||--o{ ADMIN_AUDIT_LOG  : "gerceklestirir"
```

> **Not.** Yukarıdaki diyagram Markdown önizleyicilerde (GitHub, VS Code Mermaid eklentisi, Cursor) otomatik olarak görsel şemaya dönüştürülür. PDF teslimi için diyagram `https://mermaid.live` üzerinden SVG/PNG olarak dışa aktarılıp rapora eklenmelidir.

---

## 4. Detaylı ER Diyagramı (Nitelikler ve Anahtarlar ile)

Aşağıdaki diyagram, Aşama 3 gerçekleştirimiyle birebir uyumlu olacak şekilde her varlığın temel niteliklerini, birincil anahtarını (PK) ve yabancı anahtarlarını (FK) içerir.

```mermaid
erDiagram
    USER {
      INT       id PK
      VARCHAR   username  "UNIQUE, NOT NULL"
      VARCHAR   email     "UNIQUE, CHECK LIKE '%@%'"
      VARCHAR   password_hash "NOT NULL"
      VARCHAR   country
      DATE      birth_date
      TINYINT   is_active "DEFAULT 1"
      DATETIME  created_at "DEFAULT NOW()"
    }

    ROLE {
      INT       id PK
      VARCHAR   code "UNIQUE"
      VARCHAR   name
    }

    USER_ROLE {
      INT user_id PK,FK
      INT role_id PK,FK
    }

    ANIME {
      INT       id PK
      INT       mal_id "UNIQUE"
      VARCHAR   title "NOT NULL"
      VARCHAR   title_english
      TEXT      synopsis
      VARCHAR   type
      VARCHAR   status
      VARCHAR   source
      SMALLINT  year
      SMALLINT  episodes_count
      DECIMAL   score "CHECK 0-10"
      INT       rank_no
      INT       popularity
      INT       members
      INT       favorites_count
      INT       reviews_count
      DECIMAL   avg_user_rating
      TINYINT   is_active "DEFAULT 1 (soft delete)"
      DATETIME  created_at
      DATETIME  updated_at
    }

    STUDIO {
      INT     id PK
      VARCHAR name "UNIQUE"
      VARCHAR country
    }

    GENRE {
      INT     id PK
      VARCHAR name "UNIQUE"
    }

    ANIME_STUDIO {
      INT anime_id  PK,FK
      INT studio_id PK,FK
    }

    ANIME_GENRE {
      INT anime_id PK,FK
      INT genre_id PK,FK
    }

    SEASON {
      INT      id PK
      SMALLINT year
      ENUM     season_name "winter|spring|summer|fall"
    }

    ANIME_SEASON {
      INT anime_id  PK,FK
      INT season_id PK,FK
    }

    EPISODE {
      INT       id PK
      INT       anime_id FK
      SMALLINT  episode_no "UNIQUE(anime_id, episode_no)"
      VARCHAR   title
      SMALLINT  duration_min
      DATE      aired_at
    }

    RATING {
      INT      id PK
      INT      user_id  FK
      INT      anime_id FK
      TINYINT  score "CHECK 1-10, UNIQUE(user_id,anime_id)"
      DATETIME rated_at
    }

    REVIEW {
      INT      id PK
      INT      user_id  FK
      INT      anime_id FK
      TEXT     review_text
      TINYINT  spoiler_flag
      DATETIME created_at
    }

    WATCHLIST {
      INT      id PK
      INT      user_id  FK
      INT      anime_id FK
      ENUM     state "plan_to_watch|watching|completed|dropped|on_hold"
      TINYINT  priority "CHECK 1-5"
      DATETIME added_at
    }

    WATCH_HISTORY {
      BIGINT   id PK
      INT      user_id    FK
      INT      episode_id FK
      DATETIME watched_at
      INT      progress_sec
    }

    INGEST_RUN {
      INT      id PK
      VARCHAR  source_name
      DATETIME started_at
      DATETIME finished_at
      ENUM     status "running|success|failed"
      INT      total_items
    }

    INGEST_RUN_ITEM {
      INT      id PK
      INT      ingest_run_id FK
      INT      anime_id      FK "ON DELETE SET NULL"
      ENUM     action_type   "insert|update|skip|error"
      VARCHAR  message
    }

    ADMIN_AUDIT_LOG {
      BIGINT   id PK
      INT      admin_user_id FK
      VARCHAR  entity_name
      INT      entity_id
      ENUM     action_type "create|update|delete|restore"
      JSON     old_data
      JSON     new_data
      DATETIME created_at
    }

    USER            ||--o{ USER_ROLE        : "atanir"
    ROLE            ||--o{ USER_ROLE        : "atanir"
    ANIME           ||--o{ ANIME_GENRE      : "kategorize"
    GENRE           ||--o{ ANIME_GENRE      : "kategorize"
    ANIME           ||--o{ ANIME_STUDIO     : "uretilir"
    STUDIO          ||--o{ ANIME_STUDIO     : "uretir"
    ANIME           ||--o{ ANIME_SEASON     : "yayinlanir"
    SEASON          ||--o{ ANIME_SEASON     : "ait olur"
    ANIME           ||--o{ EPISODE          : "sahiptir"
    USER            ||--o{ RATING           : "puanlar"
    ANIME           ||--o{ RATING           : "puan alir"
    USER            ||--o{ REVIEW           : "yazar"
    ANIME           ||--o{ REVIEW           : "yorum alir"
    USER            ||--o{ WATCHLIST        : "ekler"
    ANIME           ||--o{ WATCHLIST        : "listelenir"
    USER            ||--o{ WATCH_HISTORY    : "izler"
    EPISODE         ||--o{ WATCH_HISTORY    : "izlenir"
    INGEST_RUN      ||--o{ INGEST_RUN_ITEM  : "icerir"
    ANIME           |o--o{ INGEST_RUN_ITEM  : "etkilenir"
    USER            ||--o{ ADMIN_AUDIT_LOG  : "gerceklestirir"
```

---

## 5. Varlıklar ve Nitelikler (Ayrıntılı Liste)

Her varlık için; nitelik adı, veri tipi, anahtar/kısıt rolü ve kısa açıklama verilmiştir. Alt çizgili (_italic_) nitelikler türetilmiş (derived) veya denormalize önbelleklenmiş niteliklerdir ve trigger/uygulama tarafından güncellenir.

### 5.1 USER
| Nitelik | Tip | Rol | Açıklama |
|---|---|---|---|
| id | INT | **PK** | Otomatik artan |
| username | VARCHAR(50) | UNIQUE, NOT NULL | Giriş adı |
| email | VARCHAR(150) | UNIQUE, NOT NULL, CHECK LIKE '%@%' | E-posta |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt özetlenmiş parola |
| country | VARCHAR(80) | — | Ülke |
| birth_date | DATE | — | Doğum tarihi |
| is_active | TINYINT(1) | DEFAULT 1 | Soft delete göstergesi |
| created_at | DATETIME | DEFAULT NOW() | Kayıt zamanı |

### 5.2 ROLE
| Nitelik | Tip | Rol | Açıklama |
|---|---|---|---|
| id | INT | **PK** | — |
| code | VARCHAR(20) | UNIQUE | `admin`, `user` |
| name | VARCHAR(50) | NOT NULL | Görünen ad |

### 5.3 USER_ROLE (Birleşim / Junction)
| Nitelik | Tip | Rol | Açıklama |
|---|---|---|---|
| user_id | INT | **PK**, FK → USER(id), ON DELETE CASCADE | — |
| role_id | INT | **PK**, FK → ROLE(id), ON DELETE CASCADE | — |

### 5.4 ANIME
| Nitelik | Tip | Rol | Açıklama |
|---|---|---|---|
| id | INT | **PK** | — |
| mal_id | INT | UNIQUE | MyAnimeList kimliği |
| title | VARCHAR(255) | NOT NULL | Özgün başlık |
| title_english | VARCHAR(255) | — | İngilizce başlık |
| synopsis | TEXT | — | Özet |
| type | VARCHAR(20) | INDEX | TV, Movie, OVA, ONA, Special, Music |
| status | VARCHAR(40) | INDEX | airing, finished, upcoming |
| source | VARCHAR(60) | — | Manga, Light Novel, Original... |
| year | SMALLINT | INDEX | Yayın yılı |
| episodes_count | SMALLINT | DEFAULT 0 | Bölüm sayısı |
| score | DECIMAL(4,2) | CHECK 0-10 | Dış kaynak skoru |
| rank_no | INT | — | Sıralama |
| popularity | INT | INDEX | Popülerlik sırası |
| members | INT | — | Üye sayısı |
| _favorites_count_ | INT | Türetilmiş | Favori sayısı (opsiyonel) |
| _reviews_count_ | INT | Türetilmiş (TRIGGER) | Trigger ile güncellenir |
| _avg_user_rating_ | DECIMAL(4,2) | Türetilmiş (TRIGGER) | Trigger ile güncellenir |
| is_active | TINYINT(1) | DEFAULT 1 | Soft delete |
| created_at / updated_at | DATETIME | — | Zaman damgası |

**Ek indeksler:** `(type, status)`, `(year, score)`, `popularity` ve **FULLTEXT(title, title_english, synopsis)**.

### 5.5 STUDIO
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| name | VARCHAR(150) | UNIQUE, NOT NULL |
| country | VARCHAR(80) | — |

### 5.6 GENRE
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| name | VARCHAR(80) | UNIQUE, NOT NULL |

### 5.7 ANIME_STUDIO (Junction N-N)
| Nitelik | Tip | Rol |
|---|---|---|
| anime_id | INT | PK, FK → ANIME(id) CASCADE |
| studio_id | INT | PK, FK → STUDIO(id) CASCADE |

### 5.8 ANIME_GENRE (Junction N-N)
| Nitelik | Tip | Rol |
|---|---|---|
| anime_id | INT | PK, FK → ANIME(id) CASCADE |
| genre_id | INT | PK, FK → GENRE(id) CASCADE |

### 5.9 SEASON
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| year | SMALLINT | NOT NULL |
| season_name | ENUM | winter/spring/summer/fall |
| (year, season_name) | — | UNIQUE |

### 5.10 ANIME_SEASON (Junction N-N)
| Nitelik | Tip | Rol |
|---|---|---|
| anime_id | INT | PK, FK → ANIME(id) CASCADE |
| season_id | INT | PK, FK → SEASON(id) CASCADE |

### 5.11 EPISODE (Zayıf Varlık)
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| anime_id | INT | FK → ANIME(id) CASCADE (zayıf varlığın sahibi) |
| episode_no | SMALLINT | UNIQUE(anime_id, episode_no) |
| title | VARCHAR(255) | — |
| duration_min | SMALLINT | — |
| aired_at | DATE | — |

### 5.12 RATING (İlişki Tablosu)
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| user_id | INT | FK → USER(id) CASCADE |
| anime_id | INT | FK → ANIME(id) CASCADE |
| score | TINYINT | CHECK 1-10 |
| rated_at | DATETIME | DEFAULT NOW() |
| (user_id, anime_id) | — | UNIQUE (bir kullanıcı bir animeye tek puan) |

### 5.13 REVIEW
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| user_id | INT | FK → USER(id) CASCADE |
| anime_id | INT | FK → ANIME(id) CASCADE |
| review_text | TEXT | NOT NULL |
| spoiler_flag | TINYINT(1) | DEFAULT 0 |
| created_at | DATETIME | DEFAULT NOW() |

### 5.14 WATCHLIST
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| user_id | INT | FK → USER(id) CASCADE |
| anime_id | INT | FK → ANIME(id) CASCADE |
| state | ENUM | plan_to_watch, watching, completed, dropped, on_hold |
| priority | TINYINT | CHECK 1-5 |
| added_at | DATETIME | DEFAULT NOW() |
| (user_id, anime_id) | — | UNIQUE |

### 5.15 WATCH_HISTORY
| Nitelik | Tip | Rol |
|---|---|---|
| id | BIGINT | PK |
| user_id | INT | FK → USER(id) CASCADE |
| episode_id | INT | FK → EPISODE(id) CASCADE |
| watched_at | DATETIME | DEFAULT NOW() |
| progress_sec | INT | DEFAULT 0 |

### 5.16 INGEST_RUN
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| source_name | VARCHAR(60) | — |
| started_at | DATETIME | DEFAULT NOW() |
| finished_at | DATETIME | — |
| status | ENUM | running, success, failed |
| total_items | INT | — |

### 5.17 INGEST_RUN_ITEM
| Nitelik | Tip | Rol |
|---|---|---|
| id | INT | PK |
| ingest_run_id | INT | FK → INGEST_RUN(id) CASCADE |
| anime_id | INT | FK → ANIME(id) **ON DELETE SET NULL** |
| action_type | ENUM | insert, update, skip, error |
| message | VARCHAR(500) | — |

### 5.18 ADMIN_AUDIT_LOG
| Nitelik | Tip | Rol |
|---|---|---|
| id | BIGINT | PK |
| admin_user_id | INT | FK → USER(id) CASCADE |
| entity_name | VARCHAR(60) | (anime, genre, studio...) |
| entity_id | INT | Etkilenen satırın id'si |
| action_type | ENUM | create, update, delete, restore |
| old_data | JSON | — |
| new_data | JSON | — |
| created_at | DATETIME | DEFAULT NOW() |

---

## 6. Kardinalite ve Katılım Özeti

| İkili İlişki | Kardinalite | USER/Sol Katılım | Sağ Katılım | Birleşim Tablosu |
|---|---|---|---|---|
| USER — ROLE | N : M | Kısmi | Kısmi | USER_ROLE |
| ANIME — GENRE | N : M | Kısmi | Tam | ANIME_GENRE |
| ANIME — STUDIO | N : M | Kısmi | Kısmi | ANIME_STUDIO |
| ANIME — SEASON | N : M | Kısmi | Kısmi | ANIME_SEASON |
| ANIME — EPISODE | 1 : N | Kısmi | **Tam** (episode zayıf varlık) | — |
| USER — ANIME (RATING) | N : M | Kısmi | Kısmi | RATING (UNIQUE user+anime) |
| USER — ANIME (REVIEW) | 1 : N (çoklu) | Kısmi | Kısmi | REVIEW |
| USER — ANIME (WATCHLIST) | N : M | Kısmi | Kısmi | WATCHLIST (UNIQUE user+anime) |
| USER — EPISODE (HISTORY) | 1 : N | Kısmi | Kısmi | WATCH_HISTORY |
| INGEST_RUN — ANIME | N : M | Tam | Kısmi | INGEST_RUN_ITEM (SET NULL) |
| USER(admin) — AUDIT | 1 : N | Kısmi | Tam | — |

---

## 7. Zayıf Varlıklar, Türetilmiş ve Çoklu-değerli Nitelikler

- **Zayıf varlık:** `EPISODE`, `ANIME` olmadan bağımsız anlam ifade etmez. Tanımlayıcısı `(anime_id, episode_no)` bileşik benzersizliği ile desteklenir.
- **Türetilmiş nitelikler:** `anime.avg_user_rating`, `anime.reviews_count`. Bunlar ratings/reviews tablolarından hesaplanabilir olmasına rağmen performans ve raporlama kolaylığı için **trigger** ile önbelleklenir.
- **Çoklu-değerli nitelikler:** Bir animenin birden çok türü, birden çok stüdyosu ve birden çok sezonu olabilir. Bunlar normalizasyon ilkesine uygun olarak ayrı junction tabloları ile modellenmiştir.
- **Bileşik nitelikler:** `SEASON.(year, season_name)` iki parçalı bileşik bir tanımlayıcı olarak ele alınmıştır; ayrıca tekil `id` yüzey anahtarı da sunulmuştur.

---

## 8. Normalleştirme Notu

Şema, en az **3NF** düzeyinde normalleştirilmiştir:

- Tüm nitelikler atomiktir (1NF).
- Bileşik PK'lara sahip junction tablolarında kısmi bağımlılık yoktur (2NF).
- Geçişli bağımlılıklar (ör. kullanıcı üzerinden stüdyo bilgisi) bulunmaz; her nitelik doğrudan birincil anahtara bağlıdır (3NF).
- `anime.avg_user_rating` ve `anime.reviews_count` bilinçli birer **denormalizasyon** örneğidir ve trigger ile tutarlı tutulur; performans amacıyla eklenmiştir.

---

## 9. Diyagramın PDF / PNG'ye Dönüştürülmesi

Teslim için yalnızca Markdown yerine görsel bir PDF/PNG de istenirse:

1. `docs/02-er-diyagrami.md` dosyasını Cursor / VS Code'da açın, Mermaid önizlemesini etkinleştirin → PDF olarak yazdırın.
2. Alternatif: Mermaid blokunu https://mermaid.live adresine yapıştırıp **SVG / PNG** olarak dışa aktarın ve proje raporuna (Aşama 4) ekleyin.

---

## 10. Ek: Uygulamaya Geçiş

Bu ER modeli, Aşama 3 için `db/schema.sql` içinde birebir DDL olarak gerçekleştirilmiştir. Varlıklar ve ilişkiler; `CREATE TABLE`, `FOREIGN KEY`, `UNIQUE`, `CHECK`, `INDEX`, `FULLTEXT`, `VIEW`, `TRIGGER`, `PROCEDURE`, `FUNCTION` yapılarıyla desteklenmiştir. Örnek SQL sorgu kümesi `db/queries.sql` dosyasında yer almaktadır.

---

*Bu diyagram ve açıklamalar, Aşama 1 Veri Gereksinimleri dokümanıyla tutarlıdır. Aşama 3 teslim aşamasında bu şema üzerinde tanımlı olan ileri düzey SQL yapıları (VIEW, TRIGGER, PROCEDURE, FUNCTION, WINDOW, CTE vb.) demonstre edilecektir.*
