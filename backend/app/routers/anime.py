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
        cur.execute("SELECT * FROM anime WHERE id = %s", (anime_id,))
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

    anime["genres"] = genres
    anime["studios"] = studios
    anime["reviews"] = reviews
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


@router.get("/meta/stats")
def stats() -> dict:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT
                COUNT(*) AS total_anime,
                SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active_anime,
                ROUND(AVG(score), 2) AS avg_score,
                MAX(score) AS max_score,
                SUM(members) AS total_members
            FROM anime
            """
        )
        summary = cur.fetchone()

        cur.execute(
            """
            SELECT g.name, COUNT(*) AS total
            FROM genres g
            JOIN anime_genres ag ON ag.genre_id = g.id
            GROUP BY g.name
            ORDER BY total DESC
            LIMIT 10
            """
        )
        top_genres = cur.fetchall()

    return {"summary": summary, "top_genres": top_genres}
