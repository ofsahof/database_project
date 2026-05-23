import time

import requests

from .database import get_cursor


JIKAN_URL = "https://api.jikan.moe/v4/top/anime"


def _genre_id(cur, name: str) -> int:
    cur.execute("SELECT id FROM genres WHERE name = %s", (name,))
    row = cur.fetchone()
    if row:
        return row["id"]
    cur.execute("INSERT INTO genres (name) VALUES (%s)", (name,))
    return cur.lastrowid


def _studio_id(cur, name: str) -> int:
    cur.execute("SELECT id FROM studios WHERE name = %s", (name,))
    row = cur.fetchone()
    if row:
        return row["id"]
    cur.execute("INSERT INTO studios (name) VALUES (%s)", (name,))
    return cur.lastrowid


def ingest_top_anime(limit: int = 100) -> dict:
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO ingest_runs (source_name, status) VALUES ('jikan_top', 'running')"
        )
        run_id = cur.lastrowid

    collected = 0
    page = 1

    try:
        while collected < limit:
            resp = requests.get(JIKAN_URL, params={"page": page}, timeout=20)
            resp.raise_for_status()
            items = resp.json().get("data", [])
            if not items:
                break

            with get_cursor(commit=True) as cur:
                for item in items:
                    if collected >= limit:
                        break

                    cur.execute(
                        """
                        CALL sp_upsert_anime(
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                        )
                        """,
                        (
                            item.get("mal_id"),
                            item.get("title") or "Unknown",
                            item.get("title_english"),
                            (item.get("synopsis") or "").strip() or None,
                            item.get("type"),
                            item.get("status"),
                            item.get("source"),
                            item.get("year"),
                            item.get("episodes") or 0,
                            item.get("score") or 0.0,
                            item.get("rank"),
                            item.get("popularity"),
                            item.get("members") or 0,
                        ),
                    )

                    cur.execute(
                        "SELECT id FROM anime WHERE mal_id = %s",
                        (item.get("mal_id"),),
                    )
                    row = cur.fetchone()
                    if not row:
                        continue
                    anime_id = row["id"]

                    cur.execute("DELETE FROM anime_genres WHERE anime_id = %s", (anime_id,))
                    cur.execute("DELETE FROM anime_studios WHERE anime_id = %s", (anime_id,))

                    for g in item.get("genres", []):
                        gid = _genre_id(cur, g["name"])
                        cur.execute(
                            "INSERT IGNORE INTO anime_genres (anime_id, genre_id) VALUES (%s, %s)",
                            (anime_id, gid),
                        )
                    for s in item.get("studios", []):
                        sid = _studio_id(cur, s["name"])
                        cur.execute(
                            "INSERT IGNORE INTO anime_studios (anime_id, studio_id) VALUES (%s, %s)",
                            (anime_id, sid),
                        )

                    cur.execute(
                        """
                        INSERT INTO ingest_run_items (ingest_run_id, anime_id, action_type, message)
                        VALUES (%s, %s, 'update', %s)
                        """,
                        (run_id, anime_id, f"sayfa={page}"),
                    )
                    collected += 1

            page += 1
            time.sleep(0.4)

        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE ingest_runs
                SET finished_at = CURRENT_TIMESTAMP, status = 'success', total_items = %s
                WHERE id = %s
                """,
                (collected, run_id),
            )
        return {"ok": True, "collected": collected, "run_id": run_id}

    except Exception as exc:
        with get_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE ingest_runs
                SET finished_at = CURRENT_TIMESTAMP, status = 'failed'
                WHERE id = %s
                """,
                (run_id,),
            )
        return {"ok": False, "error": str(exc), "collected": collected}
