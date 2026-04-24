from contextlib import contextmanager
from typing import Any, Iterator

import mysql.connector

from .config import settings


def _new_connection() -> Any:
    return mysql.connector.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_database,
        autocommit=False,
        charset="utf8mb4",
        use_unicode=True,
        connection_timeout=10,
    )


@contextmanager
def get_conn() -> Iterator[Any]:
    conn = _new_connection()
    try:
        yield conn
    finally:
        try:
            conn.close()
        except Exception:
            pass


@contextmanager
def get_cursor(dictionary: bool = True, commit: bool = False) -> Iterator[Any]:
    with get_conn() as conn:
        cursor = conn.cursor(dictionary=dictionary)
        try:
            yield cursor
            if commit:
                conn.commit()
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass
            raise
        finally:
            try:
                cursor.close()
            except Exception:
                pass
