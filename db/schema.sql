-- =========================================================
-- Anime Site Database Schema
-- MySQL 8.x
-- Ders odakli: DDL, FK, UNIQUE, CHECK, INDEX, VIEW, TRIGGER,
--              STORED PROCEDURE, FUNCTION, TRANSACTION, FULLTEXT
-- =========================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS admin_audit_logs;
DROP TABLE IF EXISTS ingest_run_items;
DROP TABLE IF EXISTS ingest_runs;
DROP TABLE IF EXISTS watch_history;
DROP TABLE IF EXISTS watchlist;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS ratings;
DROP TABLE IF EXISTS episodes;
DROP TABLE IF EXISTS anime_seasons;
DROP TABLE IF EXISTS seasons;
DROP TABLE IF EXISTS anime_genres;
DROP TABLE IF EXISTS anime_studios;
DROP TABLE IF EXISTS genres;
DROP TABLE IF EXISTS studios;
DROP TABLE IF EXISTS anime;
DROP TABLE IF EXISTS user_roles;
DROP TABLE IF EXISTS roles;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------
-- Kullanicilar ve Rol Sistemi
-- ---------------------------------------------------------
CREATE TABLE users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL,
    email         VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    country       VARCHAR(80)  DEFAULT NULL,
    birth_date    DATE         DEFAULT NULL,
    is_active     TINYINT(1)   NOT NULL DEFAULT 1,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_users_username (username),
    UNIQUE KEY uq_users_email    (email),
    CONSTRAINT chk_users_email CHECK (email LIKE '%@%')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE roles (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE user_roles (
    user_id INT NOT NULL,
    role_id INT NOT NULL,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------
-- Icerik: Anime, Studio, Genre, Sezon, Bolum
-- ---------------------------------------------------------
CREATE TABLE anime (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    mal_id            INT          DEFAULT NULL,
    title             VARCHAR(255) NOT NULL,
    title_english     VARCHAR(255) DEFAULT NULL,
    synopsis          TEXT         DEFAULT NULL,
    type              VARCHAR(20)  DEFAULT NULL,
    status            VARCHAR(40)  DEFAULT NULL,
    source            VARCHAR(60)  DEFAULT NULL,
    year              SMALLINT     DEFAULT NULL,
    episodes_count    SMALLINT     DEFAULT 0,
    score             DECIMAL(4,2) DEFAULT 0.00,
    rank_no           INT          DEFAULT NULL,
    popularity        INT          DEFAULT NULL,
    members           INT          DEFAULT 0,
    favorites_count   INT          DEFAULT 0,
    reviews_count     INT          DEFAULT 0,
    avg_user_rating   DECIMAL(4,2) DEFAULT 0.00,
    is_active         TINYINT(1)   NOT NULL DEFAULT 1,
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                     ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_anime_mal_id (mal_id),
    KEY idx_anime_type_status   (type, status),
    KEY idx_anime_year_score    (year, score),
    KEY idx_anime_popularity    (popularity),
    FULLTEXT KEY ft_anime_text  (title, title_english, synopsis),
    CONSTRAINT chk_anime_score CHECK (score BETWEEN 0 AND 10)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE studios (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(150) NOT NULL UNIQUE,
    country VARCHAR(80)  DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE genres (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE anime_studios (
    anime_id  INT NOT NULL,
    studio_id INT NOT NULL,
    PRIMARY KEY (anime_id, studio_id),
    FOREIGN KEY (anime_id)  REFERENCES anime(id)   ON DELETE CASCADE,
    FOREIGN KEY (studio_id) REFERENCES studios(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE anime_genres (
    anime_id INT NOT NULL,
    genre_id INT NOT NULL,
    PRIMARY KEY (anime_id, genre_id),
    FOREIGN KEY (anime_id) REFERENCES anime(id)  ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES genres(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE seasons (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    year        SMALLINT NOT NULL,
    season_name ENUM('winter','spring','summer','fall') NOT NULL,
    UNIQUE KEY uq_season (year, season_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE anime_seasons (
    anime_id  INT NOT NULL,
    season_id INT NOT NULL,
    PRIMARY KEY (anime_id, season_id),
    FOREIGN KEY (anime_id)  REFERENCES anime(id)   ON DELETE CASCADE,
    FOREIGN KEY (season_id) REFERENCES seasons(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE episodes (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    anime_id     INT NOT NULL,
    episode_no   SMALLINT NOT NULL,
    title        VARCHAR(255) DEFAULT NULL,
    duration_min SMALLINT DEFAULT NULL,
    aired_at     DATE DEFAULT NULL,
    UNIQUE KEY uq_episode (anime_id, episode_no),
    FOREIGN KEY (anime_id) REFERENCES anime(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------
-- Kullanici Etkilesimi: Rating, Review, Watchlist, History
-- ---------------------------------------------------------
CREATE TABLE ratings (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    user_id   INT NOT NULL,
    anime_id  INT NOT NULL,
    score     TINYINT NOT NULL,
    rated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_rating (user_id, anime_id),
    FOREIGN KEY (user_id)  REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (anime_id) REFERENCES anime(id) ON DELETE CASCADE,
    CONSTRAINT chk_rating_score CHECK (score BETWEEN 1 AND 10)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE reviews (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    anime_id     INT NOT NULL,
    review_text  TEXT NOT NULL,
    spoiler_flag TINYINT(1) NOT NULL DEFAULT 0,
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)  REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (anime_id) REFERENCES anime(id) ON DELETE CASCADE,
    KEY idx_reviews_anime (anime_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE watchlist (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    user_id   INT NOT NULL,
    anime_id  INT NOT NULL,
    state     ENUM('plan_to_watch','watching','completed','dropped','on_hold') NOT NULL DEFAULT 'plan_to_watch',
    priority  TINYINT NOT NULL DEFAULT 3,
    added_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_watchlist (user_id, anime_id),
    FOREIGN KEY (user_id)  REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (anime_id) REFERENCES anime(id) ON DELETE CASCADE,
    CONSTRAINT chk_priority CHECK (priority BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE watch_history (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    episode_id   INT NOT NULL,
    watched_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    progress_sec INT NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (episode_id) REFERENCES episodes(id) ON DELETE CASCADE,
    KEY idx_history_user (user_id, watched_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------
-- Operasyon / Audit
-- ---------------------------------------------------------
CREATE TABLE ingest_runs (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    source_name VARCHAR(60) NOT NULL,
    started_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at DATETIME DEFAULT NULL,
    status      ENUM('running','success','failed') NOT NULL DEFAULT 'running',
    total_items INT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ingest_run_items (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    ingest_run_id  INT NOT NULL,
    anime_id       INT DEFAULT NULL,
    action_type    ENUM('insert','update','skip','error') NOT NULL,
    message        VARCHAR(500) DEFAULT NULL,
    FOREIGN KEY (ingest_run_id) REFERENCES ingest_runs(id) ON DELETE CASCADE,
    FOREIGN KEY (anime_id)      REFERENCES anime(id)       ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE admin_audit_logs (
    id             BIGINT AUTO_INCREMENT PRIMARY KEY,
    admin_user_id  INT NOT NULL,
    entity_name    VARCHAR(60) NOT NULL,
    entity_id      INT DEFAULT NULL,
    action_type    ENUM('create','update','delete','restore') NOT NULL,
    old_data       JSON DEFAULT NULL,
    new_data       JSON DEFAULT NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_user_id) REFERENCES users(id) ON DELETE CASCADE,
    KEY idx_audit_entity (entity_name, entity_id),
    KEY idx_audit_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------
-- VIEWS
-- ---------------------------------------------------------
CREATE OR REPLACE VIEW v_anime_card AS
SELECT
    a.id,
    a.title,
    a.title_english,
    a.year,
    a.type,
    a.status,
    a.score,
    a.avg_user_rating,
    a.popularity,
    a.members,
    a.favorites_count,
    a.reviews_count,
    a.is_active,
    GROUP_CONCAT(DISTINCT g.name ORDER BY g.name SEPARATOR ', ') AS genres,
    GROUP_CONCAT(DISTINCT s.name ORDER BY s.name SEPARATOR ', ') AS studios
FROM anime a
LEFT JOIN anime_genres  ag ON ag.anime_id  = a.id
LEFT JOIN genres        g  ON g.id         = ag.genre_id
LEFT JOIN anime_studios asu ON asu.anime_id = a.id
LEFT JOIN studios       s  ON s.id         = asu.studio_id
GROUP BY a.id;

CREATE OR REPLACE VIEW v_popular_anime AS
SELECT *
FROM v_anime_card
WHERE is_active = 1
ORDER BY popularity ASC, score DESC;

CREATE OR REPLACE VIEW v_user_stats AS
SELECT
    u.id                                  AS user_id,
    u.username,
    COUNT(DISTINCT r.anime_id)            AS rated_count,
    COALESCE(AVG(r.score), 0)             AS avg_given_score,
    COUNT(DISTINCT rv.id)                 AS reviews_count,
    COUNT(DISTINCT w.anime_id)            AS watchlist_count
FROM users u
LEFT JOIN ratings  r  ON r.user_id  = u.id
LEFT JOIN reviews  rv ON rv.user_id = u.id
LEFT JOIN watchlist w ON w.user_id  = u.id
GROUP BY u.id;

-- ---------------------------------------------------------
-- TRIGGERS: rating degistikce anime ortalamasini guncelle
-- ---------------------------------------------------------
DELIMITER $$

CREATE TRIGGER trg_rating_after_insert
AFTER INSERT ON ratings
FOR EACH ROW
BEGIN
    UPDATE anime
    SET avg_user_rating = (
        SELECT COALESCE(AVG(score), 0)
        FROM ratings
        WHERE anime_id = NEW.anime_id
    )
    WHERE id = NEW.anime_id;
END$$

CREATE TRIGGER trg_rating_after_update
AFTER UPDATE ON ratings
FOR EACH ROW
BEGIN
    UPDATE anime
    SET avg_user_rating = (
        SELECT COALESCE(AVG(score), 0)
        FROM ratings
        WHERE anime_id = NEW.anime_id
    )
    WHERE id = NEW.anime_id;
END$$

CREATE TRIGGER trg_rating_after_delete
AFTER DELETE ON ratings
FOR EACH ROW
BEGIN
    UPDATE anime
    SET avg_user_rating = (
        SELECT COALESCE(AVG(score), 0)
        FROM ratings
        WHERE anime_id = OLD.anime_id
    )
    WHERE id = OLD.anime_id;
END$$

CREATE TRIGGER trg_review_after_insert
AFTER INSERT ON reviews
FOR EACH ROW
BEGIN
    UPDATE anime
    SET reviews_count = reviews_count + 1
    WHERE id = NEW.anime_id;
END$$

CREATE TRIGGER trg_review_after_delete
AFTER DELETE ON reviews
FOR EACH ROW
BEGIN
    UPDATE anime
    SET reviews_count = GREATEST(reviews_count - 1, 0)
    WHERE id = OLD.anime_id;
END$$

-- ---------------------------------------------------------
-- STORED FUNCTION: normalize edilmis puan
-- ---------------------------------------------------------
CREATE FUNCTION fn_normalized_score(p_score DECIMAL(4,2), p_members INT)
RETURNS DECIMAL(6,3)
DETERMINISTIC
BEGIN
    DECLARE weight DECIMAL(6,3);
    SET weight = LEAST(1.0, p_members / 100000.0);
    RETURN ROUND(p_score * weight, 3);
END$$

-- ---------------------------------------------------------
-- STORED PROCEDURE: upsert anime + iliski tablolari
-- ---------------------------------------------------------
CREATE PROCEDURE sp_upsert_anime(
    IN p_mal_id INT,
    IN p_title VARCHAR(255),
    IN p_title_english VARCHAR(255),
    IN p_synopsis TEXT,
    IN p_type VARCHAR(20),
    IN p_status VARCHAR(40),
    IN p_source VARCHAR(60),
    IN p_year SMALLINT,
    IN p_episodes SMALLINT,
    IN p_score DECIMAL(4,2),
    IN p_rank INT,
    IN p_popularity INT,
    IN p_members INT
)
BEGIN
    INSERT INTO anime (
        mal_id, title, title_english, synopsis, type, status, source,
        year, episodes_count, score, rank_no, popularity, members
    )
    VALUES (
        p_mal_id, p_title, p_title_english, p_synopsis, p_type, p_status, p_source,
        p_year, p_episodes, p_score, p_rank, p_popularity, p_members
    )
    ON DUPLICATE KEY UPDATE
        title           = VALUES(title),
        title_english   = VALUES(title_english),
        synopsis        = VALUES(synopsis),
        type            = VALUES(type),
        status          = VALUES(status),
        source          = VALUES(source),
        year            = VALUES(year),
        episodes_count  = VALUES(episodes_count),
        score           = VALUES(score),
        rank_no         = VALUES(rank_no),
        popularity      = VALUES(popularity),
        members         = VALUES(members);
END$$

DELIMITER ;

-- ---------------------------------------------------------
-- Seed: roller
-- ---------------------------------------------------------
INSERT INTO roles (code, name) VALUES
    ('admin', 'Administrator'),
    ('user',  'Standard User');
