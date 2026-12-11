from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    name: str


class MovieOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    movie_id: int
    title: str
    release_date: str | None = None
    imdb_url: str | None = None
    genres: list[str] = []
