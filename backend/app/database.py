from contextlib import contextmanager
from typing import Any, Iterator

import mysql.connector

from .config import settings


@contextmanager
def get_cursor(dictionary: bool = True, commit: bool = False) -> Iterator[Any]:
    conn = mysql.connector.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_database,
        autocommit=False,
        connection_timeout=10,
    )
    cur = conn.cursor(dictionary=dictionary)
    try:
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()
