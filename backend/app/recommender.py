from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from .config import DATA_DIR

GENRES = ["unknown", "Action", "Adventure", "Animation", "Children's", "Comedy", "Crime",
          "Documentary", "Drama", "Fantasy", "Film-Noir", "Horror", "Musical", "Mystery",
          "Romance", "Sci-Fi", "Thriller", "War", "Western"]

class MovieRecommender:
    def __init__(self):
        self.movies = pd.DataFrame()
        self.ratings = pd.DataFrame()
        self.genre_matrix = None
        self.rating_matrix = None
        self.item_similarity = None
        self.status = "Dataset not loaded. Add MovieLens 100K files to the data/ folder."
        self.load()

    def load(self):
        data_dir = Path(DATA_DIR)
        item_path, data_path = data_dir / "u.item", data_dir / "u.data"
        if not item_path.exists() or not data_path.exists():
            return
        try:
            cols = ["movie_id", "title", "release_date", "video_release_date", "imdb_url"] + GENRES
            movies = pd.read_csv(item_path, sep="|", encoding="latin-1", names=cols, usecols=range(24))
            movies["genres"] = movies[GENRES].apply(
                lambda row: [g for g, value in row.items() if int(value) == 1], axis=1)
            ratings = pd.read_csv(data_path, sep="\t", names=["user_id", "movie_id", "rating", "timestamp"])
            self.movies = movies[["movie_id", "title", "release_date", "imdb_url", "genres"]].copy()
            self.ratings = ratings
            self.genre_matrix = np.asarray(movies[GENRES], dtype=float)
            self.rating_matrix = ratings.pivot_table(index="user_id", columns="movie_id", values="rating")
            filled = self.rating_matrix.fillna(0)
            self.item_similarity = cosine_similarity(filled.T)
            self.status = f"Loaded {len(ratings):,} ratings, {len(self.rating_matrix):,} users and {len(movies):,} movies."
        except Exception as exc:
            self.status = f"Dataset load failed: {exc}"

    def movie_records(self):
        if self.movies.empty:
            return []
        return self.movies.replace({np.nan: None}).to_dict("records")
