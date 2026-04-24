from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)
    country: Optional[str] = None


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    is_admin: bool


class AnimeIn(BaseModel):
    title: str
    title_english: Optional[str] = None
    synopsis: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    source: Optional[str] = None
    year: Optional[int] = None
    episodes_count: Optional[int] = 0
    score: Optional[float] = 0.0
    rank_no: Optional[int] = None
    popularity: Optional[int] = None
    members: Optional[int] = 0
    genre_ids: list[int] = []
    studio_ids: list[int] = []


class AnimeUpdate(BaseModel):
    title: Optional[str] = None
    title_english: Optional[str] = None
    synopsis: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    source: Optional[str] = None
    year: Optional[int] = None
    episodes_count: Optional[int] = None
    score: Optional[float] = None
    rank_no: Optional[int] = None
    popularity: Optional[int] = None
    members: Optional[int] = None
    is_active: Optional[bool] = None
    genre_ids: Optional[list[int]] = None
    studio_ids: Optional[list[int]] = None


class GenreIn(BaseModel):
    name: str


class StudioIn(BaseModel):
    name: str
    country: Optional[str] = None


class RatingIn(BaseModel):
    anime_id: int
    score: int = Field(ge=1, le=10)


class ReviewIn(BaseModel):
    anime_id: int
    review_text: str
    spoiler_flag: bool = False


class WatchlistIn(BaseModel):
    anime_id: int
    state: str = "plan_to_watch"
    priority: int = Field(default=3, ge=1, le=5)
