from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from ..database import get_cursor


router = APIRouter(prefix="/anime", tags=["anime"])


SORT_MAP = {
    "score_desc":      "a.score DESC",
    "score_asc":       "a.score ASC",
    "popularity_asc":  "a.popularity ASC",
    "popularity_desc": "a.popularity DESC",
    "members_desc":    "a.members DESC",
    "year_desc":       "a.year DESC",
    "year_asc":        "a.year ASC",
    "newest":          "a.created_at DESC",
    "reviews_desc":    "a.reviews_count DESC",
}


@router.get("")
def list_anime(
    search: Optional[str] = None,
    genre_id: Optional[int] = None,
    studio_id: Optional[int] = None,
    type: Optional[str] = Query(default=None, pattern="^(TV|Movie|OVA|ONA|Special|Music)$"),
    status: Optional[str] = None,
    year_min: Optional[int] = None,
    year_max: Optional[int] = None,
    score_min: Optional[float] = None,
    score_max: Optional[float] = None,
    sort: str = "popularity_asc",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    include_inactive: bool = False,
) -> dict:
    order_by = SORT_MAP.get(sort, "a.popularity ASC")

    where = ["1=1"]
    params: list = []

    if not include_inactive:
        where.append("a.is_active = 1")
    if search:
        where.append("(a.title LIKE %s OR a.title_english LIKE %s)")
        like = f"%{search}%"
        params.extend([like, like])
    if type:
        where.append("a.type = %s")
        params.append(type)
    if status:
        where.append("a.status = %s")
        params.append(status)
    if year_min is not None:
        where.append("a.year >= %s")
        params.append(year_min)
    if year_max is not None:
        where.append("a.year <= %s")
        params.append(year_max)
    if score_min is not None:
        where.append("a.score >= %s")
        params.append(score_min)
    if score_max is not None:
        where.append("a.score <= %s")
        params.append(score_max)
    if genre_id is not None:
        where.append("EXISTS (SELECT 1 FROM anime_genres ag WHERE ag.anime_id = a.id AND ag.genre_id = %s)")
        params.append(genre_id)
    if studio_id is not None:
        where.append("EXISTS (SELECT 1 FROM anime_studios asu WHERE asu.anime_id = a.id AND asu.studio_id = %s)")
        params.append(studio_id)

    where_sql = " AND ".join(where)
    offset = (page - 1) * page_size

    count_sql = f"SELECT COUNT(*) AS total FROM anime a WHERE {where_sql}"

    list_sql = f"""
        SELECT
            a.id, a.title, a.title_english, a.year, a.type, a.status, a.source,
            a.score, a.avg_user_rating, a.popularity, a.members, a.favorites_count,
            a.reviews_count, a.episodes_count, a.is_active,
            (SELECT GROUP_CONCAT(g.name ORDER BY g.name SEPARATOR ', ')
             FROM anime_genres ag JOIN genres g ON g.id = ag.genre_id
             WHERE ag.anime_id = a.id) AS genres,
            (SELECT GROUP_CONCAT(s.name ORDER BY s.name SEPARATOR ', ')
             FROM anime_studios asu JOIN studios s ON s.id = asu.studio_id
             WHERE asu.anime_id = a.id) AS studios
        FROM anime a
        WHERE {where_sql}
        ORDER BY {order_by}
        LIMIT %s OFFSET %s
    """

    with get_cursor() as cur:
        cur.execute(count_sql, params)
        total = cur.fetchone()["total"]

        cur.execute(list_sql, params + [page_size, offset])
        items = cur.fetchall()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": items,
    }


@router.get("/{anime_id}")
def get_anime(anime_id: int) -> dict:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, mal_id, title, title_english, synopsis, type, status, source,
                   year, episodes_count, score, avg_user_rating, rank_no, popularity,
                   members, favorites_count, reviews_count, is_active, created_at, updated_at
            FROM anime WHERE id = %s
            """,
            (anime_id,),
        )
        anime = cur.fetchone()
        if not anime:
            raise HTTPException(status_code=404, detail="Anime not found")

        cur.execute(
            """
            SELECT g.id, g.name FROM genres g
            JOIN anime_genres ag ON ag.genre_id = g.id
            WHERE ag.anime_id = %s ORDER BY g.name
            """,
            (anime_id,),
        )
        genres = cur.fetchall()

        cur.execute(
            """
            SELECT s.id, s.name, s.country FROM studios s
            JOIN anime_studios asu ON asu.studio_id = s.id
            WHERE asu.anime_id = %s ORDER BY s.name
            """,
            (anime_id,),
        )
        studios = cur.fetchall()

        cur.execute(
            """
            SELECT r.id, r.review_text, r.spoiler_flag, r.created_at,
                   u.id AS user_id, u.username
            FROM reviews r
            JOIN users u ON u.id = r.user_id
            WHERE r.anime_id = %s
            ORDER BY r.created_at DESC
            LIMIT 50
            """,
            (anime_id,),
        )
        reviews = cur.fetchall()

        cur.execute(
            """
            SELECT e.id, e.episode_no, e.title, e.duration_min, e.aired_at
            FROM episodes e
            WHERE e.anime_id = %s
            ORDER BY e.episode_no
            """,
            (anime_id,),
        )
        episodes = cur.fetchall()

        cur.execute(
            """
            SELECT s.id, s.year, s.season_name
            FROM seasons s
            JOIN anime_seasons ans ON ans.season_id = s.id
            WHERE ans.anime_id = %s
            ORDER BY s.year, s.season_name
            """,
            (anime_id,),
        )
        seasons = cur.fetchall()

    anime["genres"] = genres
    anime["studios"] = studios
    anime["reviews"] = reviews
    anime["episodes"] = episodes
    anime["seasons"] = seasons
    return anime


@router.get("/meta/genres")
def list_genres() -> list[dict]:
    with get_cursor() as cur:
        cur.execute("SELECT id, name FROM genres ORDER BY name")
        return cur.fetchall()


@router.get("/meta/studios")
def list_studios() -> list[dict]:
    with get_cursor() as cur:
        cur.execute("SELECT id, name, country FROM studios ORDER BY name")
        return cur.fetchall()


@router.get("/popular")
def popular_anime(limit: int = 10) -> list[dict]:
    """v_popular_anime view kullanir."""
    with get_cursor() as cur:
        cur.execute("SELECT * FROM v_popular_anime LIMIT %s", (limit,))
        return cur.fetchall()


@router.get("/meta/stats")
def stats() -> dict:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT COUNT(*) AS total_anime,
                   SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active_anime,
                   ROUND(AVG(score), 2) AS avg_score
            FROM anime
            """
        )
        summary = cur.fetchone()

        cur.execute(
            """
            SELECT title, score, members,
                   fn_normalized_score(score, members) AS normalized_score
            FROM anime
            WHERE is_active = 1
            ORDER BY normalized_score DESC
            LIMIT 5
            """
        )
        top_normalized = cur.fetchall()

    return {"summary": summary, "top_normalized": top_normalized}


