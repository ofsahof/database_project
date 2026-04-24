from fastapi import APIRouter, HTTPException

from ..database import get_cursor
from ..schemas import LoginIn, RegisterIn, TokenOut
from ..security import create_access_token, hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut)
def register(payload: RegisterIn) -> TokenOut:
    password_hash = hash_password(payload.password)

    with get_cursor(commit=True) as cur:
        cur.execute(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (payload.username, payload.email),
        )
        if cur.fetchone():
            raise HTTPException(status_code=400, detail="Username or email already exists")

        cur.execute(
            """
            INSERT INTO users (username, email, password_hash, country)
            VALUES (%s, %s, %s, %s)
            """,
            (payload.username, payload.email, password_hash, payload.country),
        )
        user_id = cur.lastrowid

        cur.execute(
            """
            INSERT INTO user_roles (user_id, role_id)
            SELECT %s, id FROM roles WHERE code = 'user'
            """,
            (user_id,),
        )

    token = create_access_token({"sub": str(user_id), "username": payload.username})
    return TokenOut(access_token=token, username=payload.username, is_admin=False)


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn) -> TokenOut:
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT u.id, u.username, u.password_hash, u.is_active,
                   MAX(CASE WHEN r.code = 'admin' THEN 1 ELSE 0 END) AS is_admin
            FROM users u
            LEFT JOIN user_roles ur ON ur.user_id = u.id
            LEFT JOIN roles r       ON r.id       = ur.role_id
            WHERE u.username = %s
            GROUP BY u.id
            """,
            (payload.username,),
        )
        user = cur.fetchone()

    if not user or not user["is_active"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": str(user["id"]), "username": user["username"]})
    return TokenOut(
        access_token=token,
        username=user["username"],
        is_admin=bool(user["is_admin"]),
    )
