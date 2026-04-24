from fastapi import APIRouter, Depends, Query

from ..database import get_cursor
from ..deps import require_admin
from ..ingest import ingest_top_anime


router = APIRouter(prefix="/admin/ingest", tags=["ingest"])


@router.post("")
def run_ingest(limit: int = Query(default=100, ge=1, le=500),
               admin=Depends(require_admin)) -> dict:
    return ingest_top_anime(limit=limit)


@router.get("/runs")
def list_runs(admin=Depends(require_admin)) -> list[dict]:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT id, source_name, started_at, finished_at, status, total_items
            FROM ingest_runs
            ORDER BY started_at DESC
            LIMIT 50
            """
        )
        return cur.fetchall()
