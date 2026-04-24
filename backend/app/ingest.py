import time

import requests

from .database import get_conn


JIKAN_URL = "https://api.jikan.moe/v4/top/anime"


def _get_or_create(cur, table: str, name_col: str, name: str) -> int:
    cur.execute(f"SELECT id FROM {table} WHERE {name_col} = %s", (name,))
    row = cur.fetchone()
    if row:
        return row[0] if not isinstance(row, dict) else row["id"]
    cur.execute(f"INSERT INTO {table} ({name_col}) VALUES (%s)", (name,))
    return cur.lastrowid


def ingest_top_anime(limit: int = 100) -> dict:
    collected = 0
    page = 1

    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO ingest_runs (source_name, status) VALUES (%s, 'running')",
            ("jikan_top",),
        )
        run_id = cur.lastrowid
        conn.commit()

        try:
            while collected < limit:
                resp = requests.get(JIKAN_URL, params={"page": page}, timeout=20)
                resp.raise_for_status()
                data = resp.json().get("data", [])
                if not data:
                    break

                for item in data:
                    if collected >= limit:
                        break

                    cur.execute(
                        """
                        CALL sp_upsert_anime(
                            %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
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
                    anime_id = row[0]

                    cur.execute("DELETE FROM anime_genres  WHERE anime_id = %s", (anime_id,))
                    cur.execute("DELETE FROM anime_studios WHERE anime_id = %s", (anime_id,))

                    for g in item.get("genres", []):
                        gid = _get_or_create(cur, "genres", "name", g["name"])
                        cur.execute(
                            "INSERT IGNORE INTO anime_genres (anime_id, genre_id) VALUES (%s,%s)",
                            (anime_id, gid),
                        )
                    for s in item.get("studios", []):
                        sid = _get_or_create(cur, "studios", "name", s["name"])
                        cur.execute(
                            "INSERT IGNORE INTO anime_studios (anime_id, studio_id) VALUES (%s,%s)",
                            (anime_id, sid),
                        )

                    cur.execute(
                        """
                        INSERT INTO ingest_run_items (ingest_run_id, anime_id, action_type, message)
                        VALUES (%s, %s, 'update', %s)
                        """,
                        (run_id, anime_id, f"page={page}"),
                    )
                    collected += 1

                conn.commit()
                page += 1
                time.sleep(0.4)

            cur.execute(
                """
                UPDATE ingest_runs
                SET finished_at = CURRENT_TIMESTAMP,
                    status = 'success',
                    total_items = %s
                WHERE id = %s
                """,
                (collected, run_id),
            )
            conn.commit()
        except Exception as exc:
            conn.rollback()
            cur.execute(
                """
                UPDATE ingest_runs
                SET finished_at = CURRENT_TIMESTAMP, status = 'failed'
                WHERE id = %s
                """,
                (run_id,),
            )
            conn.commit()
            return {"ok": False, "error": str(exc), "collected": collected}

    return {"ok": True, "collected": collected, "run_id": run_id}
