from fastapi import APIRouter, Depends, HTTPException

from ..database import get_cursor
from ..deps import get_current_user
from ..schemas import RatingIn, ReviewIn, WatchHistoryIn, WatchlistIn


router = APIRouter(prefix="/me", tags=["me"])


@router.get("")
def me(user: dict = Depends(get_current_user)) -> dict:
    return user


@router.get("/watchlist")
def get_watchlist(user: dict = Depends(get_current_user)) -> list[dict]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT w.id, w.state, w.priority, w.added_at,
                   a.id AS anime_id, a.title, a.title_english, a.score, a.year, a.type
            FROM watchlist w
            JOIN anime a ON a.id = w.anime_id
            WHERE w.user_id = %s
            ORDER BY w.added_at DESC
            """,
            (user["id"],),
        )
        return cur.fetchall()


@router.post("/watchlist")
def add_to_watchlist(payload: WatchlistIn, user: dict = Depends(get_current_user)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute(
            """
            INSERT INTO watchlist (user_id, anime_id, state, priority)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                state = VALUES(state),
                priority = VALUES(priority)
            """,
            (user["id"], payload.anime_id, payload.state, payload.priority),
        )
    return {"ok": True}


@router.delete("/watchlist/{anime_id}")
def remove_from_watchlist(anime_id: int, user: dict = Depends(get_current_user)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute(
            "DELETE FROM watchlist WHERE user_id = %s AND anime_id = %s",
            (user["id"], anime_id),
        )
    return {"ok": True}


@router.post("/ratings")
def rate(payload: RatingIn, user: dict = Depends(get_current_user)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT id FROM anime WHERE id = %s", (payload.anime_id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Anime not found")

        cur.execute(
            """
            INSERT INTO ratings (user_id, anime_id, score)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE score = VALUES(score), rated_at = CURRENT_TIMESTAMP
            """,
            (user["id"], payload.anime_id, payload.score),
        )
    return {"ok": True}


@router.post("/reviews")
def add_review(payload: ReviewIn, user: dict = Depends(get_current_user)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT id FROM anime WHERE id = %s", (payload.anime_id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Anime not found")

        cur.execute(
            """
            INSERT INTO reviews (user_id, anime_id, review_text, spoiler_flag)
            VALUES (%s, %s, %s, %s)
            """,
            (user["id"], payload.anime_id, payload.review_text, int(payload.spoiler_flag)),
        )
    return {"ok": True}


@router.get("/stats")
def my_stats(user: dict = Depends(get_current_user)) -> dict:
    with get_cursor() as cur:
        cur.execute("SELECT * FROM v_user_stats WHERE user_id = %s", (user["id"],))
        return cur.fetchone() or {}


@router.get("/history")
def watch_history(user: dict = Depends(get_current_user)) -> list[dict]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT h.id, h.watched_at, h.progress_sec,
                   e.episode_no, e.title AS episode_title,
                   a.id AS anime_id, a.title AS anime_title
            FROM watch_history h
            JOIN episodes e ON e.id = h.episode_id
            JOIN anime a ON a.id = e.anime_id
            WHERE h.user_id = %s
            ORDER BY h.watched_at DESC
            LIMIT 50
            """,
            (user["id"],),
        )
        return cur.fetchall()


@router.post("/history")
def log_watch(payload: WatchHistoryIn, user: dict = Depends(get_current_user)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT id FROM episodes WHERE id = %s", (payload.episode_id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Bolum bulunamadi")

        cur.execute(
            """
            INSERT INTO watch_history (user_id, episode_id, progress_sec)
            VALUES (%s, %s, %s)
            """,
            (user["id"], payload.episode_id, payload.progress_sec),
        )
    return {"ok": True}
