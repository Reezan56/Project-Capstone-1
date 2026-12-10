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
