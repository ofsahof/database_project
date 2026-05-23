import time

import mysql.connector
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import get_cursor
from .routers import admin, anime, auth, ingest, user
from .security import hash_password


app = FastAPI(title="AnimeDB API", version="1.0.0")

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


def _fix_seed_passwords() -> None:
    """Eski/yanlis seed hash'lerini Admin123! ve User123! ile gunceller."""
    fixes = (
        ("admin", "Admin123!"),
        ("testuser", "User123!"),
    )
    with get_cursor(commit=True) as cur:
        for username, password in fixes:
            cur.execute(
                "UPDATE users SET password_hash = %s WHERE username = %s",
                (hash_password(password), username),
            )


@app.on_event("startup")
def on_startup() -> None:
    for _ in range(15):
        try:
            with get_cursor() as cur:
                cur.execute("SELECT 1")
            try:
                _fix_seed_passwords()
            except Exception:
                pass
            return
        except mysql.connector.Error:
            time.sleep(2)


@app.get("/health")
def health() -> dict:
    with get_cursor() as cur:
        cur.execute("SELECT 1 AS ok")
        cur.fetchone()
    return {"status": "ok"}
