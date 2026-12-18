-- MySQL schema for the Intelligent Hybrid Movie Recommender.
-- Generated from backend/app/models.py. The API creates these tables automatically on startup;
-- this file is a reference for the report and for manual setup.

CREATE TABLE app_users (
    user_id INTEGER NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT now(),
    PRIMARY KEY (user_id)
);

CREATE UNIQUE INDEX ix_app_users_email ON app_users (email);

CREATE INDEX ix_app_users_user_id ON app_users (user_id);

CREATE TABLE movies (
    movie_id INTEGER NOT NULL AUTO_INCREMENT,
    title VARCHAR(500) NOT NULL,
    release_date VARCHAR(30),
    imdb_url TEXT,
    genres_json TEXT NOT NULL,
    PRIMARY KEY (movie_id)
);

CREATE INDEX ix_movies_movie_id ON movies (movie_id);

CREATE INDEX ix_movies_title ON movies (title);

CREATE TABLE ratings (
    rating_id INTEGER NOT NULL AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    rating FLOAT NOT NULL,
    created_at DATETIME DEFAULT now(),
    PRIMARY KEY (rating_id),
    CONSTRAINT uq_user_movie_rating UNIQUE (user_id, movie_id),
    FOREIGN KEY(user_id) REFERENCES app_users (user_id),
    FOREIGN KEY(movie_id) REFERENCES movies (movie_id)
);

CREATE TABLE recommendation_logs (
    log_id INTEGER NOT NULL AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    model VARCHAR(30) NOT NULL,
    score FLOAT NOT NULL,
    generated_at DATETIME DEFAULT now(),
    PRIMARY KEY (log_id),
    FOREIGN KEY(user_id) REFERENCES app_users (user_id),
    FOREIGN KEY(movie_id) REFERENCES movies (movie_id)
);
