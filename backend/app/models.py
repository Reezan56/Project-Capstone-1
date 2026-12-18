from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, UniqueConstraint, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "app_users"
    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")


class Movie(Base):
    __tablename__ = "movies"
    movie_id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False, index=True)
    release_date = Column(String(30), nullable=True)
    imdb_url = Column(Text, nullable=True)
    genres_json = Column(Text, nullable=False, default="[]")
    ratings = relationship("Rating", back_populates="movie", cascade="all, delete-orphan")


class Rating(Base):
    __tablename__ = "ratings"
    rating_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("app_users.user_id"), nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.movie_id"), nullable=False)
    rating = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    user = relationship("User", back_populates="ratings")
    movie = relationship("Movie", back_populates="ratings")
    __table_args__ = (UniqueConstraint("user_id", "movie_id", name="uq_user_movie_rating"),)


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"
    log_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("app_users.user_id"), nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.movie_id"), nullable=False)
    model = Column(String(30), nullable=False)
    score = Column(Float, nullable=False)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
