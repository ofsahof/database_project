-- Seed dosyasi: temel admin kullanici, ornek user, birkac ornek kayit
-- Not: Asil anime verileri backend'in ingest job'u ile Jikan API'den cekilecek.

-- Admin sifresi: Admin123!  (bcrypt hashi asagida)
INSERT INTO users (username, email, password_hash, country)
VALUES ('admin', 'admin@anime.local',
        '$2b$12$q7CuZk9yYQx1j8nDQkKpYO9i1S/1mQG4S3.qM4wVpP5k1D3D5h5N2',
        'TR');

-- Test kullanicisi sifresi: User123!
INSERT INTO users (username, email, password_hash, country)
VALUES ('testuser', 'user@anime.local',
        '$2b$12$f2Zr4dQq5gQk7H1vq7mD1O4mMJFfy3J6vjZrGHv7Y3YfhC8CQNn22',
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
