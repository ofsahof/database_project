import time

import mysql.connector
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import get_cursor
from .routers import admin, anime, auth, ingest, user
from .security import hash_password


app = FastAPI(
    title="Anime Site API",
    description="Veritabani yonetimi dersi icin MySQL + FastAPI + React projesi",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(anime.router)
app.include_router(user.router)
app.include_router(admin.router)
app.include_router(ingest.router)


def _bootstrap_admin() -> None:
    """Ensure an admin user exists so initial login works."""
    with get_cursor(commit=True) as cur:
        cur.execute(
            "SELECT id FROM users WHERE username = %s",
            (settings.admin_bootstrap_username,),
        )
        existing = cur.fetchone()
        if existing:
            admin_id = existing["id"]
            cur.execute(
                "UPDATE users SET password_hash = %s WHERE id = %s",
                (hash_password(settings.admin_bootstrap_password), admin_id),
            )
        else:
            cur.execute(
                """
                INSERT INTO users (username, email, password_hash, country)
                VALUES (%s, %s, %s, 'TR')
                """,
                (
                    settings.admin_bootstrap_username,
                    f"{settings.admin_bootstrap_username}@anime.local",
                    hash_password(settings.admin_bootstrap_password),
                ),
            )
            admin_id = cur.lastrowid

        cur.execute(
            """
            INSERT IGNORE INTO user_roles (user_id, role_id)
            SELECT %s, id FROM roles WHERE code = 'admin'
            """,
            (admin_id,),
        )


@app.on_event("startup")
def on_startup() -> None:
    for attempt in range(30):
        try:
            with get_cursor() as cur:
                cur.execute("SELECT 1")
            break
        except mysql.connector.Error:
            time.sleep(2)
    try:
        _bootstrap_admin()
    except Exception:
        pass


@app.get("/health")
def health() -> dict:
    try:
        with get_cursor() as cur:
            cur.execute("SELECT 1 AS ok")
            cur.fetchone()
        return {"status": "ok"}
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}
