# Machine learning design

Code: `backend/app/recommender.py` (class `MovieRecommender`). Dataset: MovieLens 100K in `data/`.

## Data

- `data/u.data`: 100,000 ratings (943 users, 1,682 movies, ratings 1-5).
- `data/u.item`: movie metadata including 19 binary genre flags.
- Check the files with `python scripts/check_dataset.py` (expects 100,000 rating rows and 1,682 movie rows).

## What is built on load

When the API starts, `MovieRecommender.load()` reads both files and builds:

1. `movies`: movie id, title, release date, IMDb URL and a list of genre names.
2. `genre_matrix`: movies x 19 genre flags (content features).
3. `rating_matrix`: users x movies pivot of ratings (collaborative features).
4. `item_similarity`: cosine similarity between movies, computed from the rating matrix with missing values as 0.

`status` holds a human-readable message (rows loaded, or the reason loading failed) and is shown by
`GET /api/health` and in the UI sidebar.

## Recommendation methods

**Content-based (`_content_scores`).** The user's profile is the rating-weighted average of the genre vectors of
the movies they rated 4 or higher. Every movie is scored by the cosine similarity between that profile and its genre vector.

**Collaborative (`_collab_scores`).** Item-based neighbourhood method. For each movie the user rated, the 30 most similar
movies (by `item_similarity`) are candidates. A candidate's score is the similarity-weighted average of the user's ratings
of the movies it is neighbour to.

**Hybrid (`recommend`).** Both score sets are min-max normalised (`_normalize`) and combined:

`H(u,m) = alpha * C(u,m) + beta * K(u,m)`, with `alpha, beta >= 0` and `alpha + beta = 1` (default 0.5 / 0.5).
The API rejects other weights with HTTP 422.

**Fallbacks.** With no ratings from the user, movies are ranked by their mean MovieLens rating (cold start). In the collaborative and hybrid models, a movie
with no neighbour evidence gets a small popularity-based score instead of 0.
Movies the user already rated are never recommended. `k` is limited to 1-100.

## Notes

- App accounts are separate from MovieLens users, so recommendations use only the ratings a user submits in the app.
- `sklearn.neighbors.NearestNeighbors` is imported in `recommender.py` but the neighbour search is done directly on
  the cosine similarity matrix with `numpy.argsort`.
- Unit tests for the score normalisation are in `backend/tests/test_recommender.py` (run `pytest` from `backend/`).

## Evaluation (`evaluation`, served by `GET /api/evaluation`)

- Split: reproducible random 80/20 holdout of `u.data` (`random_state=42`).
- Model evaluated: a rating-prediction baseline, `0.5 * user mean + 0.5 * item mean`, clipped to 1-5, with the global
  training mean used for unseen users or movies.
- Metrics: MAE, RMSE and the number of test ratings.

The endpoint does **not** evaluate the content, collaborative or hybrid recommenders and does not compute
Precision@K, Recall@K or NDCG@K, so no claim that the hybrid method beats a baseline can be made from it yet.
For the report, a ranking evaluation of all three recommenders on a fixed split (for example the provided
`u1.base`/`u1.test` ... `u5.base`/`u5.test` folds) would still need to be implemented.
