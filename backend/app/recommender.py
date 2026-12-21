from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import NearestNeighbors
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

    def _user_ratings(self, user_id, app_ratings):
        # Application account IDs are independent from MovieLens IDs. Use ratings submitted in this app.
        if app_ratings:
            return {int(r.movie_id): float(r.rating) for r in app_ratings}
        return {}

    def _content_scores(self, user_ratings):
        if self.movies.empty or self.genre_matrix is None:
            return {}
        liked = [mid for mid, rating in user_ratings.items() if rating >= 4]
        if not liked:
            return {}
        id_to_idx = {int(mid): i for i, mid in enumerate(self.movies.movie_id)}
        indices = [id_to_idx[mid] for mid in liked if mid in id_to_idx]
        if not indices:
            return {}
        weights = np.array([user_ratings[int(self.movies.iloc[i].movie_id)] for i in indices])
        profile = np.average(self.genre_matrix[indices], axis=0, weights=weights)
        sims = cosine_similarity(profile.reshape(1, -1), self.genre_matrix)[0]
        return {int(mid): float(score) for mid, score in zip(self.movies.movie_id, sims)}

    def _collab_scores(self, user_ratings):
        if self.movies.empty or self.item_similarity is None or not user_ratings:
            return {}
        id_to_idx = {int(mid): i for i, mid in enumerate(self.rating_matrix.columns)}
        scores, weights = {}, {}
        for mid, rating in user_ratings.items():
            if mid not in id_to_idx:
                continue
            idx = id_to_idx[mid]
            similarities = self.item_similarity[idx]
            # Item-based KNN: retain the nearest 30 neighbours for each rated item.
            nearest = np.argsort(similarities)[::-1][1:31]
            for j in nearest:
                candidate = int(self.rating_matrix.columns[j])
                if candidate in user_ratings:
                    continue
                sim = max(float(similarities[j]), 0.0)
                scores[candidate] = scores.get(candidate, 0.0) + sim * rating
                weights[candidate] = weights.get(candidate, 0.0) + sim
        return {mid: score / weights[mid] for mid, score in scores.items() if weights[mid] > 0}

    @staticmethod
    def _normalize(values):
        if not values:
            return {}
        lo, hi = min(values.values()), max(values.values())
        if hi - lo < 1e-12:
            return {k: 1.0 for k in values}
        return {k: (v - lo) / (hi - lo) for k, v in values.items()}

    def recommend(self, user_id, app_ratings, model="hybrid", k=10, alpha=0.5, beta=0.5):
        if self.movies.empty:
            return []
        if alpha < 0 or beta < 0 or abs(alpha + beta - 1) > 1e-6:
            raise ValueError("alpha and beta must be non-negative and sum to 1")
        user_ratings = self._user_ratings(user_id, app_ratings)
        rated = set(user_ratings)
        content = self._normalize(self._content_scores(user_ratings))
        collab = self._normalize(self._collab_scores(user_ratings))
        # Popularity is a cold-start fallback and is explicitly labelled as benchmark popularity.
        popularity = self.ratings.groupby("movie_id").rating.mean().to_dict() if not self.ratings.empty else {}
        output = []
        for row in self.movies.to_dict("records"):
            mid = int(row["movie_id"])
            if mid in rated:
                continue
            c, cf = content.get(mid, 0.0), collab.get(mid, 0.0)
            if model == "content":
                score, reason = c, "Similar genres to movies you rated highly"
            elif model == "collaborative":
                score, reason = cf, "Similar rating patterns in the benchmark"
            else:
                score = alpha * c + beta * cf
                reason = "Combined genre similarity and collaborative rating patterns"
            if not user_ratings:
                score = float(popularity.get(mid, 0.0))
                reason = "Popular among MovieLens benchmark users (cold-start fallback)"
            elif score == 0 and model in ("collaborative", "hybrid"):
                score = float(popularity.get(mid, 0.0)) * 0.01
                reason = "Popularity fallback where neighbour evidence is limited"
            output.append({"movie_id": mid, "title": row["title"],
                           "release_date": row["release_date"] if pd.notna(row["release_date"]) else None,
                           "genres": row["genres"], "score": float(score), "reason": reason})
        output.sort(key=lambda x: x["score"], reverse=True)
        return output[:max(1, min(int(k), 100))]

    def evaluation(self):
        if self.ratings.empty:
            return {"status": self.status, "metrics": {}}
        # Reproducible random holdout; compare a global-mean baseline to user and item means.
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import mean_absolute_error, mean_squared_error
        train, test = train_test_split(self.ratings, test_size=0.2, random_state=42)
        global_mean = float(train.rating.mean())
        user_mean = train.groupby("user_id").rating.mean().to_dict()
        item_mean = train.groupby("movie_id").rating.mean().to_dict()
        predictions = [0.5 * user_mean.get(int(r.user_id), global_mean) +
                       0.5 * item_mean.get(int(r.movie_id), global_mean) for r in test.itertuples()]
        actual = test.rating.to_numpy()
        pred = np.clip(np.asarray(predictions), 1, 5)
        return {"status": self.status, "split": "80/20 random holdout, seed=42",
                "metrics": {"MAE": round(float(mean_absolute_error(actual, pred)), 4),
                            "RMSE": round(float(np.sqrt(mean_squared_error(actual, pred))), 4),
                            "test_ratings": int(len(test))},
                "note": "This endpoint reports a simple rating baseline, not a claimed hybrid-model result. Implement full per-user top-K ranking evaluation before academic submission."}
