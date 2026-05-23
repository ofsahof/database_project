# Olası Hoca Soruları ve Cevaplar

Sunum öncesi bu listeyi okuyun; ezber değil, **kendi cümlelerinizle** anlatın.

---

## Modelleme ve normalizasyon

**S: Kaç tablo var ve neden bu kadar çok?**  
C: 17 tablo. Kullanıcı, içerik, etkileşim ve operasyon (ingest, audit) ayrıldı. N-N ilişkiler junction tablolarında (`anime_genres`, `user_roles`).

**S: 3NF sağlıyor musunuz?**  
C: Evet; tür/stüdyo tekrar etmiyor, junction ile çoklu değerler ayrıldı. `avg_user_rating` bilinçli denormalizasyon; trigger ile tutarlı.

**S: Soft delete neden?**  
C: `anime.is_active = 0` ile kayıt silinmeden gizlenir; audit ve geçmiş veri korunur. Hard delete admin’de isteğe bağlı.

**S: Zayıf varlık var mı?**  
C: `episodes` anime olmadan anlamsız; tanımlayıcı `(anime_id, episode_no)`.

---

## SQL özellikleri

**S: TRIGGER neden kullandınız?**  
C: Her puan/yorumda `AVG` hesaplamak yerine `anime` üzerinde önbellek güncellenir; liste performansı ve basit raporlama.

**S: VIEW ile normal tablo farkı?**  
C: VIEW saklı sorgu; `v_user_stats` karmaşık JOIN/aggregate’i tek yerde toplar. Tablo fiziksel veri tutar.

**S: PROCEDURE ile uygulama kodu farkı?**  
C: `sp_upsert_anime` upsert mantığını DB’de tek noktada toplar; ingest tekrarlı çağırır, tutarlı kalır.

**S: FULLTEXT kullanıyor musunuz?**  
C: Şemada `ft_anime_text` indeksi var. Liste araması şu an `LIKE %...%`; FULLTEXT’e geçilebilir.

**S: EXPLAIN ne gösterir?**  
C: Sorgunun indeks kullanıp kullanmadığını; `queries.sql` örnek 14’te filtreli liste için.

---

## Uygulama ve mimari

**S: Neden ORM yok?**  
C: Ders gereği SQL görünür olsun diye `mysql.connector` ve açık `cur.execute` kullanıldı.

**S: Güvenlik nasıl?**  
C: bcrypt şifre, JWT oturum, parametreli SQL (`%s`), rol kontrolü (admin). Production için secret rotation ve HTTPS gerekir.

**S: JWT nerede saklanıyor?**  
C: Tarayıcı `localStorage`; her istekte `Authorization: Bearer`.

**S: Frontend veritabanına bağlanıyor mu?**  
C: Hayır. Sadece FastAPI → MySQL. React sadece REST JSON alır.

---

## Veri ve ingest

**S: Veriler nereden geliyor?**  
C: `seed.sql` örnek 3 anime; admin ingest Jikan API’den `sp_upsert_anime` ile.

**S: ingest_runs ne işe yarar?**  
C: Her toplu çekimin durumu (running/success/failed), kaç kayıt işlendiği; hata ayıklama ve rapor.

**S: admin_audit_logs?**  
C: Kim, hangi varlıkta, ne yaptı (create/update/delete); JSON eski/yeni değer.

---

## Özellik seçimleri

**S: İzleme geçmişi neden yok arayüzde?**  
C: Şemada `watch_history` ve API endpoint var; öğrenci projesi kapsamını sade tutmak için UI’da gösterilmedi.

**S: Roller nasıl çalışıyor?**  
C: `roles` + `user_roles`. Login sorgusunda `MAX(CASE WHEN code='admin')` ile `is_admin` bayrağı.

**S: Bir kullanıcı aynı animeye iki puan verebilir mi?**  
C: Hayır. `UNIQUE (user_id, anime_id)` + `ON DUPLICATE KEY UPDATE` ile güncellenir.

---

## Docker ve çalıştırma

**S: Neden port 3307?**  
C: Yerel MySQL 3306 ile çakışmaması için Docker dış portu 3307.

**S: Veritabanını nasıl görüyorsunuz?**  
C: Docker ile **Adminer** (http://localhost:8080) — tarayıcıdan tablo ve SQL; Workbench isteğe bağlı (3307).

**S: Şema nasıl yükleniyor?**  
C: İlk container start’ta `docker-entrypoint-initdb.d` altındaki `schema.sql` ve `seed.sql` otomatik.

**S: Volume silince ne olur?**  
C: `docker compose down -v` → veritabanı sıfırlanır, seed yeniden çalışır.

---

## Kısa teknik tanımlar

| Terim | Bir cümle |
|-------|-----------|
| PK | Benzersiz satır kimliği |
| FK | Başka tabloya referans, bütünlük |
| Junction | N-N ilişki tablosu |
| CTE | Geçici sonuç seti, okunabilir sorgu |
| WINDOW | Satır içi sıralama (RANK) |
