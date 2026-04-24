-- =========================================================
-- Ders Odakli Ornek SQL Sorgulari
-- Bu dosya, projedeki veritabanina karsi calisan ve ders
-- kapsamindaki SQL konularini ornekleyen 20+ sorgu icerir.
-- =========================================================

-- 1) Basit SELECT + WHERE + ORDER BY + LIMIT
SELECT id, title, score, year
FROM anime
WHERE is_active = 1 AND year >= 2015
ORDER BY score DESC
LIMIT 10;

-- 2) INNER JOIN: anime -> genre
SELECT a.title, g.name AS genre
FROM anime a
JOIN anime_genres ag ON ag.anime_id = a.id
JOIN genres g        ON g.id        = ag.genre_id
WHERE a.year = 2023;

-- 3) LEFT JOIN: stUdyosu olmayan animeleri de listele
SELECT a.title, s.name AS studio
FROM anime a
LEFT JOIN anime_studios asu ON asu.anime_id = a.id
LEFT JOIN studios s         ON s.id         = asu.studio_id;

-- 4) GROUP BY + COUNT: tur basina anime sayisi
SELECT g.name, COUNT(*) AS anime_count
FROM genres g
JOIN anime_genres ag ON ag.genre_id = g.id
GROUP BY g.name
ORDER BY anime_count DESC;

-- 5) HAVING: 50+ uyeli ve 4+ yorumlu animeler
SELECT a.id, a.title, a.members, a.reviews_count
FROM anime a
GROUP BY a.id
HAVING a.members >= 50 AND a.reviews_count >= 4;

-- 6) Subquery (non-correlated): ortalamadan yuksek puanli animeler
SELECT title, score
FROM anime
WHERE score > (SELECT AVG(score) FROM anime WHERE is_active = 1);

-- 7) Correlated subquery: her turun en yuksek puanli animesi
SELECT a.title, a.score, g.name AS genre
FROM anime a
JOIN anime_genres ag ON ag.anime_id = a.id
JOIN genres g        ON g.id        = ag.genre_id
WHERE a.score = (
    SELECT MAX(a2.score)
    FROM anime a2
    JOIN anime_genres ag2 ON ag2.anime_id = a2.id
    WHERE ag2.genre_id = g.id
);

-- 8) CTE: stUdyo basina ortalama puan
WITH studio_avg AS (
    SELECT s.id, s.name, AVG(a.score) AS avg_score, COUNT(*) AS total
    FROM studios s
    JOIN anime_studios asu ON asu.studio_id = s.id
    JOIN anime a           ON a.id = asu.anime_id
    GROUP BY s.id
)
SELECT name, ROUND(avg_score, 2) AS avg_score, total
FROM studio_avg
WHERE total >= 2
ORDER BY avg_score DESC;

-- 9) Window function: her yil icindeki animelerin puan sIralamasi
SELECT
    title, year, score,
    RANK() OVER (PARTITION BY year ORDER BY score DESC) AS year_rank
FROM anime
WHERE year IS NOT NULL;

-- 10) DENSE_RANK ve ROW_NUMBER
SELECT
    title, score,
    DENSE_RANK() OVER (ORDER BY score DESC)  AS dense_rk,
    ROW_NUMBER() OVER (ORDER BY score DESC)  AS row_num
FROM anime;

-- 11) LAG: yil bazinda onceki yilin ortalamasi ile karsIlastIrma
WITH yearly AS (
    SELECT year, AVG(score) AS avg_score
    FROM anime
    WHERE year IS NOT NULL
    GROUP BY year
)
SELECT
    year,
    ROUND(avg_score, 2) AS avg_score,
    ROUND(LAG(avg_score) OVER (ORDER BY year), 2) AS prev_year_avg,
    ROUND(avg_score - LAG(avg_score) OVER (ORDER BY year), 2) AS diff
FROM yearly;

-- 12) UNION: yuksek puanli veya yuksek uyeli animeler
SELECT id, title, 'high_score' AS bucket FROM anime WHERE score >= 9
UNION
SELECT id, title, 'high_members' FROM anime WHERE members >= 1000000;

-- 13) FULLTEXT search
SELECT id, title, MATCH(title, title_english, synopsis) AGAINST('magic journey' IN NATURAL LANGUAGE MODE) AS relevance
FROM anime
WHERE MATCH(title, title_english, synopsis) AGAINST('magic journey' IN NATURAL LANGUAGE MODE)
ORDER BY relevance DESC;

-- 14) EXISTS
SELECT a.title
FROM anime a
WHERE EXISTS (
    SELECT 1 FROM ratings r WHERE r.anime_id = a.id AND r.score >= 9
);

-- 15) Self-join: ayni puanda olan anime ciftleri
SELECT a1.title AS anime_a, a2.title AS anime_b, a1.score
FROM anime a1
JOIN anime a2 ON a1.score = a2.score AND a1.id < a2.id
LIMIT 20;

-- 16) View kullanimi
SELECT * FROM v_popular_anime LIMIT 20;

-- 17) Stored procedure cagirma (ornek)
-- CALL sp_upsert_anime(1,'Demo','Demo EN','Synopsis...','TV','Finished Airing','Manga',2024,12,8.2,100,500,10000);

-- 18) Fonksiyon kullanimi
SELECT title, score, members, fn_normalized_score(score, members) AS normalized
FROM anime
ORDER BY normalized DESC
LIMIT 10;

-- 19) Transaction ornegi (uygulamadan da cagrilabilir)
-- START TRANSACTION;
--   INSERT INTO reviews (user_id, anime_id, review_text) VALUES (2, 1, 'Muhtesem!');
--   INSERT INTO ratings (user_id, anime_id, score) VALUES (2, 1, 9)
--     ON DUPLICATE KEY UPDATE score = VALUES(score);
--   INSERT INTO watchlist (user_id, anime_id, state) VALUES (2, 1, 'completed')
--     ON DUPLICATE KEY UPDATE state = 'completed';
-- COMMIT;

-- 20) CASE ile kategorilendirme
SELECT
    title,
    score,
    CASE
        WHEN score >= 9   THEN 'Masterpiece'
        WHEN score >= 8   THEN 'Great'
        WHEN score >= 7   THEN 'Good'
        WHEN score >= 5   THEN 'Average'
        ELSE 'Weak'
    END AS tier
FROM anime;

-- 21) EXPLAIN: index etkisini gorsellestir
EXPLAIN
SELECT * FROM anime WHERE type = 'TV' AND status = 'Finished Airing' AND year >= 2010;

-- 22) Admin audit raporu
SELECT u.username, l.entity_name, l.action_type, COUNT(*) AS cnt
FROM admin_audit_logs l
JOIN users u ON u.id = l.admin_user_id
GROUP BY u.username, l.entity_name, l.action_type
ORDER BY cnt DESC;
