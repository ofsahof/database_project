-- Seed: kullanicilar, turler ve ornek anime kayitlari

-- Admin sifresi: Admin123!  (bcrypt hashi asagida)
INSERT INTO users (username, email, password_hash, country)
VALUES ('admin', 'admin@anime.local',
        '$2b$12$vgEemjQWiTzvEVS0ItcPSOy.Sxd.mu8LKB1dZRJxnYtQQl/cpNTYO',
        'TR');

-- Test kullanicisi sifresi: User123!
INSERT INTO users (username, email, password_hash, country)
VALUES ('testuser', 'user@anime.local',
        '$2b$12$9.6HFJnwx0flfc1xKgZFFOnhbmKQq7o0tvGMDqo7P5CQOdznpc05K',
        'TR');

INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id FROM users u, roles r
WHERE u.username = 'admin' AND r.code = 'admin';

INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id FROM users u, roles r
WHERE u.username = 'testuser' AND r.code = 'user';

-- Temel turler (genre) on yuklemesi
INSERT IGNORE INTO genres (name) VALUES
    ('Action'), ('Adventure'), ('Comedy'), ('Drama'),
    ('Fantasy'), ('Horror'), ('Mystery'), ('Romance'),
    ('Sci-Fi'), ('Slice of Life'), ('Sports'), ('Supernatural'),
    ('Thriller'), ('Psychological'), ('Award Winning'), ('Suspense');

INSERT INTO anime (title, title_english, year, type, status, score, popularity, members, synopsis) VALUES
('Demon Slayer', 'Demon Slayer: Kimetsu no Yaiba', 2019, 'TV', 'Finished Airing', 8.70, 1, 2500000,
 'Tanjiro ailesini kaybettikten sonra kardesini kurtarmak icin avcilara katilir.'),
('Attack on Titan', 'Attack on Titan', 2013, 'TV', 'Finished Airing', 9.10, 2, 3000000,
 'Insanlik dev duvarlar arkasinda devlere karsi savasir.'),
('Spy x Family', 'Spy x Family', 2022, 'TV', 'Finished Airing', 8.50, 5, 1800000,
 'Casus, suikastci ve telepat cocuktan olusan sahte bir aile.');

INSERT INTO anime_genres (anime_id, genre_id)
SELECT a.id, g.id FROM anime a JOIN genres g ON g.name = 'Action'
WHERE a.title IN ('Demon Slayer', 'Attack on Titan');

INSERT INTO anime_genres (anime_id, genre_id)
SELECT a.id, g.id FROM anime a JOIN genres g ON g.name = 'Comedy'
WHERE a.title = 'Spy x Family';

INSERT INTO studios (name, country) VALUES ('ufotable', 'Japan'), ('WIT STUDIO', 'Japan');

INSERT INTO anime_studios (anime_id, studio_id)
SELECT a.id, s.id FROM anime a JOIN studios s ON s.name = 'ufotable'
WHERE a.title = 'Demon Slayer';

INSERT INTO seasons (year, season_name) VALUES (2019, 'spring'), (2013, 'spring');

INSERT INTO anime_seasons (anime_id, season_id)
SELECT a.id, s.id FROM anime a JOIN seasons s ON s.year = 2019 AND s.season_name = 'spring'
WHERE a.title = 'Demon Slayer';

INSERT INTO episodes (anime_id, episode_no, title, duration_min) VALUES
((SELECT id FROM anime WHERE title = 'Demon Slayer'), 1, 'Cruelty', 24),
((SELECT id FROM anime WHERE title = 'Demon Slayer'), 2, 'Trainer Sakonji Urokodaki', 24),
((SELECT id FROM anime WHERE title = 'Attack on Titan'), 1, 'To You, in 2000 Years', 24);
