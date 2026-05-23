-- =========================================================
-- AnimeDB - Ornek SQL Sorgulari (ders sunumu / rapor)
-- Calistirma: docker exec -it anime_mysql mysql -uanimeapp -panimeapp anime_db
-- =========================================================

USE anime_db;

-- ---------------------------------------------------------
-- 1) Temel SELECT ve filtreleme
-- ---------------------------------------------------------
SELECT id, title, year, score, popularity
FROM anime
WHERE is_active = 1 AND score >= 8.0
ORDER BY popularity ASC
LIMIT 10;

-- ---------------------------------------------------------
-- 2) INNER JOIN - anime + turler
-- ---------------------------------------------------------
SELECT a.title, g.name AS genre
FROM anime a
INNER JOIN anime_genres ag ON ag.anime_id = a.id
INNER JOIN genres g ON g.id = ag.genre_id
WHERE a.is_active = 1
ORDER BY a.title, g.name;

-- ---------------------------------------------------------
-- 3) LEFT JOIN - tum animeler ve studyo (studyosu olmayanlar dahil)
-- ---------------------------------------------------------
SELECT a.title, s.name AS studio
FROM anime a
LEFT JOIN anime_studios asu ON asu.anime_id = a.id
LEFT JOIN studios s ON s.id = asu.studio_id
WHERE a.is_active = 1;

-- ---------------------------------------------------------
-- 4) EXISTS - belirli ture sahip animeler
-- ---------------------------------------------------------
SELECT a.id, a.title, a.score
FROM anime a
WHERE a.is_active = 1
  AND EXISTS (
    SELECT 1 FROM anime_genres ag
    JOIN genres g ON g.id = ag.genre_id
    WHERE ag.anime_id = a.id AND g.name = 'Action'
  );

-- ---------------------------------------------------------
-- 5) GROUP BY + HAVING - tur basina anime sayisi
-- ---------------------------------------------------------
SELECT g.name, COUNT(*) AS anime_count
FROM genres g
JOIN anime_genres ag ON ag.genre_id = g.id
JOIN anime a ON a.id = ag.anime_id AND a.is_active = 1
GROUP BY g.name
HAVING anime_count >= 1
ORDER BY anime_count DESC;

-- ---------------------------------------------------------
-- 6) Alt sorgu - ortalama puani ustunde animeler
-- ---------------------------------------------------------
SELECT title, score
FROM anime
WHERE is_active = 1
  AND score > (SELECT AVG(score) FROM anime WHERE is_active = 1);

-- ---------------------------------------------------------
-- 7) VIEW kullanimi
-- ---------------------------------------------------------
SELECT * FROM v_popular_anime LIMIT 10;
SELECT * FROM v_user_stats;

-- ---------------------------------------------------------
-- 8) STORED FUNCTION
-- ---------------------------------------------------------
SELECT title, score, members,
       fn_normalized_score(score, members) AS normalized_score
FROM anime
WHERE is_active = 1
ORDER BY normalized_score DESC
LIMIT 10;

-- ---------------------------------------------------------
-- 9) CTE - kullanici basina puan sayisi
-- ---------------------------------------------------------
WITH user_rating_counts AS (
    SELECT user_id, COUNT(*) AS cnt, AVG(score) AS avg_score
    FROM ratings
    GROUP BY user_id
)
SELECT u.username, urc.cnt, urc.avg_score
FROM user_rating_counts urc
JOIN users u ON u.id = urc.user_id
ORDER BY urc.cnt DESC;

-- ---------------------------------------------------------
-- 10) WINDOW FUNCTION - anime icinde populerlik siralamasi
-- ---------------------------------------------------------
SELECT title, score, popularity,
       RANK() OVER (ORDER BY popularity ASC) AS pop_rank,
       DENSE_RANK() OVER (ORDER BY score DESC) AS score_rank
FROM anime
WHERE is_active = 1
LIMIT 15;

-- ---------------------------------------------------------
-- 11) UNION - iki farkli durumdan basliklar
-- ---------------------------------------------------------
SELECT title, 'high_score' AS category FROM anime WHERE score >= 9 AND is_active = 1
UNION
SELECT title, 'recent_year' AS category FROM anime WHERE year >= 2020 AND is_active = 1;

-- ---------------------------------------------------------
-- 12) Self-join benzeri - ayni yilda en az 2 anime
-- ---------------------------------------------------------
SELECT year, COUNT(*) AS cnt
FROM anime
WHERE is_active = 1 AND year IS NOT NULL
GROUP BY year
HAVING cnt >= 2
ORDER BY year DESC;

-- ---------------------------------------------------------
-- 13) Izleme listesi + kullanici (JOIN)
-- ---------------------------------------------------------
SELECT u.username, a.title, w.state, w.added_at
FROM watchlist w
JOIN users u ON u.id = w.user_id
JOIN anime a ON a.id = w.anime_id
ORDER BY w.added_at DESC;

-- ---------------------------------------------------------
-- 14) EXPLAIN - indeks kullanimi (filtreli liste sorgusu)
-- ---------------------------------------------------------
EXPLAIN SELECT id, title FROM anime
WHERE is_active = 1 AND year >= 2015
ORDER BY popularity ASC
LIMIT 20;

-- ---------------------------------------------------------
-- 15) Audit log - son admin islemleri
-- ---------------------------------------------------------
SELECT l.created_at, u.username, l.entity_name, l.action_type, l.entity_id
FROM admin_audit_logs l
JOIN users u ON u.id = l.admin_user_id
ORDER BY l.created_at DESC
LIMIT 20;
