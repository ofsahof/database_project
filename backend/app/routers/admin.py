import json

from fastapi import APIRouter, Depends, HTTPException

from ..database import get_cursor, get_conn
from ..deps import require_admin
from ..schemas import AnimeIn, AnimeUpdate, GenreIn, StudioIn


router = APIRouter(prefix="/admin", tags=["admin"])


def _audit(cur, admin_id: int, entity: str, entity_id: int | None,
           action: str, old_data=None, new_data=None) -> None:
    cur.execute(
        """
        INSERT INTO admin_audit_logs
            (admin_user_id, entity_name, entity_id, action_type, old_data, new_data)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            admin_id,
            entity,
            entity_id,
            action,
            json.dumps(old_data, default=str) if old_data else None,
            json.dumps(new_data, default=str) if new_data else None,
        ),
    )


def _replace_links(cur, anime_id: int, genre_ids: list[int] | None,
                   studio_ids: list[int] | None) -> None:
    if genre_ids is not None:
        cur.execute("DELETE FROM anime_genres WHERE anime_id = %s", (anime_id,))
        for g in genre_ids:
            cur.execute(
                "INSERT INTO anime_genres (anime_id, genre_id) VALUES (%s, %s)",
                (anime_id, g),
            )
    if studio_ids is not None:
        cur.execute("DELETE FROM anime_studios WHERE anime_id = %s", (anime_id,))
        for s in studio_ids:
            cur.execute(
                "INSERT INTO anime_studios (anime_id, studio_id) VALUES (%s, %s)",
                (anime_id, s),
            )


@router.post("/anime")
def create_anime(payload: AnimeIn, admin=Depends(require_admin)) -> dict:
    with get_conn() as conn:
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                INSERT INTO anime
                    (title, title_english, synopsis, type, status, source,
                     year, episodes_count, score, rank_no, popularity, members)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    payload.title, payload.title_english, payload.synopsis,
                    payload.type, payload.status, payload.source,
                    payload.year, payload.episodes_count, payload.score,
                    payload.rank_no, payload.popularity, payload.members,
                ),
            )
            anime_id = cur.lastrowid
            _replace_links(cur, anime_id, payload.genre_ids, payload.studio_ids)
            _audit(cur, admin["id"], "anime", anime_id, "create",
                   new_data=payload.model_dump())
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    return {"id": anime_id}


@router.put("/anime/{anime_id}")
def update_anime(anime_id: int, payload: AnimeUpdate, admin=Depends(require_admin)) -> dict:
    fields: list[str] = []
    params: list = []
    data = payload.model_dump(exclude_unset=True)

    for key in (
        "title", "title_english", "synopsis", "type", "status", "source",
        "year", "episodes_count", "score", "rank_no", "popularity", "members",
    ):
        if key in data:
            fields.append(f"{key} = %s")
            params.append(data[key])
    if "is_active" in data:
        fields.append("is_active = %s")
        params.append(int(bool(data["is_active"])))

    with get_conn() as conn:
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM anime WHERE id = %s", (anime_id,))
            old = cur.fetchone()
            if not old:
                raise HTTPException(status_code=404, detail="Anime not found")

            if fields:
                params.append(anime_id)
                cur.execute(f"UPDATE anime SET {', '.join(fields)} WHERE id = %s", params)

            _replace_links(cur, anime_id, data.get("genre_ids"), data.get("studio_ids"))

            _audit(cur, admin["id"], "anime", anime_id, "update",
                   old_data=old, new_data=data)
            conn.commit()
        except HTTPException:
            conn.rollback()
            raise
        except Exception:
            conn.rollback()
            raise

    return {"ok": True}


@router.delete("/anime/{anime_id}")
def delete_anime(anime_id: int, hard: bool = False, admin=Depends(require_admin)) -> dict:
    with get_conn() as conn:
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM anime WHERE id = %s", (anime_id,))
            old = cur.fetchone()
            if not old:
                raise HTTPException(status_code=404, detail="Anime not found")

            if hard:
                cur.execute("DELETE FROM anime WHERE id = %s", (anime_id,))
                _audit(cur, admin["id"], "anime", anime_id, "delete", old_data=old)
            else:
                cur.execute("UPDATE anime SET is_active = 0 WHERE id = %s", (anime_id,))
                _audit(cur, admin["id"], "anime", anime_id, "delete",
                       old_data=old, new_data={"is_active": 0})

            conn.commit()
        except HTTPException:
            conn.rollback()
            raise
        except Exception:
            conn.rollback()
            raise

    return {"ok": True}


@router.post("/anime/{anime_id}/restore")
def restore_anime(anime_id: int, admin=Depends(require_admin)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("UPDATE anime SET is_active = 1 WHERE id = %s", (anime_id,))
        _audit(cur, admin["id"], "anime", anime_id, "restore")
    return {"ok": True}


@router.post("/genres")
def create_genre(payload: GenreIn, admin=Depends(require_admin)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("INSERT INTO genres (name) VALUES (%s)", (payload.name,))
        gid = cur.lastrowid
        _audit(cur, admin["id"], "genre", gid, "create", new_data={"name": payload.name})
    return {"id": gid}


@router.delete("/genres/{genre_id}")
def delete_genre(genre_id: int, admin=Depends(require_admin)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT name FROM genres WHERE id = %s", (genre_id,))
        old = cur.fetchone()
        if not old:
            raise HTTPException(status_code=404, detail="Genre not found")
        cur.execute("DELETE FROM genres WHERE id = %s", (genre_id,))
        _audit(cur, admin["id"], "genre", genre_id, "delete", old_data=old)
    return {"ok": True}


@router.post("/studios")
def create_studio(payload: StudioIn, admin=Depends(require_admin)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO studios (name, country) VALUES (%s, %s)",
            (payload.name, payload.country),
        )
        sid = cur.lastrowid
        _audit(cur, admin["id"], "studio", sid, "create",
               new_data=payload.model_dump())
    return {"id": sid}


@router.delete("/studios/{studio_id}")
def delete_studio(studio_id: int, admin=Depends(require_admin)) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT name, country FROM studios WHERE id = %s", (studio_id,))
        old = cur.fetchone()
        if not old:
            raise HTTPException(status_code=404, detail="Studio not found")
        cur.execute("DELETE FROM studios WHERE id = %s", (studio_id,))
        _audit(cur, admin["id"], "studio", studio_id, "delete", old_data=old)
    return {"ok": True}


@router.get("/audit-logs")
def audit_logs(limit: int = 100, admin=Depends(require_admin)) -> list[dict]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT l.id, l.entity_name, l.entity_id, l.action_type,
                   l.created_at, u.username AS admin_username
            FROM admin_audit_logs l
            JOIN users u ON u.id = l.admin_user_id
            ORDER BY l.created_at DESC
            LIMIT %s
            """,
            (limit,),
        )
        return cur.fetchall()
