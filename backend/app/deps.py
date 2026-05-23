from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .database import get_cursor
from .security import decode_access_token


bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    if not creds:
        raise HTTPException(status_code=401, detail="Giris gerekli")
    payload = decode_access_token(creds.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Gecersiz token")

    user_id = int(payload["sub"])
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT u.id, u.username, u.email,
                   MAX(CASE WHEN r.code = 'admin' THEN 1 ELSE 0 END) AS is_admin
            FROM users u
            LEFT JOIN user_roles ur ON ur.user_id = u.id
            LEFT JOIN roles r ON r.id = ur.role_id
            WHERE u.id = %s AND u.is_active = 1
            GROUP BY u.id, u.username, u.email
            """,
            (user_id,),
        )
        row = cur.fetchone()

    if not row:
        raise HTTPException(status_code=401, detail="Kullanici bulunamadi")

    row["is_admin"] = bool(row["is_admin"])
    return row


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if not user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    return user
