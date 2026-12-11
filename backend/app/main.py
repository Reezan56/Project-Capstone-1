from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import User, Movie
from .schemas import RegisterIn, LoginIn, TokenOut
from .auth import hash_password, verify_password, create_access_token
from .config import CORS_ORIGINS
from .recommender import MovieRecommender
import json

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Intelligent Hybrid Movie Recommendation System", version="1.0.0",
              description="Cosine similarity + KNN + weighted hybrid recommendation API")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
engineer = MovieRecommender()

def sync_catalog(db: Session):
    if db.query(Movie).count() or engineer.movies.empty:
        return
    for row in engineer.movie_records():
        db.add(Movie(movie_id=int(row["movie_id"]), title=str(row["title"]),
                     release_date=row["release_date"], imdb_url=row["imdb_url"],
                     genres_json=json.dumps(row["genres"])))
    db.commit()

def movie_out(m):
    return {"movie_id": m.movie_id, "title": m.title, "release_date": m.release_date,
            "imdb_url": m.imdb_url, "genres": json.loads(m.genres_json or "[]")}

@app.on_event("startup")
def startup():
    from .database import SessionLocal
    db = SessionLocal()
    try:
        sync_catalog(db)
    finally:
        db.close()

@app.get("/api/health")
def health():
    return {"status": "ok", "dataset": engineer.status}

@app.post("/api/auth/register", response_model=TokenOut)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists")
    user = User(name=payload.name.strip(), email=email, password_hash=hash_password(payload.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(user.user_id), "name": user.name}

@app.post("/api/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_access_token(user.user_id), "name": user.name}

@app.get("/api/movies")
def movies(search: str = "", genre: str = "", limit: int = Query(100, ge=1, le=500),
           offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    sync_catalog(db)
    q = db.query(Movie)
    if search:
        q = q.filter(Movie.title.ilike(f"%{search}%"))
    items = q.order_by(Movie.title).offset(offset).limit(limit).all()
    results = [movie_out(m) for m in items]
    if genre:
        results = [m for m in results if genre.lower() in [g.lower() for g in m["genres"]]]
    return {"items": results, "count": len(results), "dataset_status": engineer.status}

@app.get("/api/movies/{movie_id}")
def movie_detail(movie_id: int, db: Session = Depends(get_db)):
    m = db.query(Movie).filter(Movie.movie_id == movie_id).first()
    if not m: raise HTTPException(404, "Movie not found")
    return movie_out(m)
