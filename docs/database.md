# Database design

The API uses SQLAlchemy (`backend/app/database.py`, `backend/app/models.py`). SQLite is the default
(`DATABASE_URL=sqlite:///./movie_recommender.db`); MySQL works by changing `DATABASE_URL`.
Tables are created automatically on API startup, and the movie catalogue is imported from
`data/u.item` the first time the API starts with an empty `movies` table.

## Tables

| Table | Purpose | Key columns |
|---|---|---|
| `app_users` | Application accounts | `user_id` (PK), `name`, `email` (unique), `password_hash`, `created_at` |
| `movies` | Catalogue imported from MovieLens `u.item` | `movie_id` (PK), `title`, `release_date`, `imdb_url`, `genres_json` |
| `ratings` | Ratings submitted by app users (1-5) | `rating_id` (PK), `user_id` (FK), `movie_id` (FK), `rating`, `created_at` |
| `recommendation_logs` | One row per recommendation the API returned | `log_id` (PK), `user_id` (FK), `movie_id` (FK), `model`, `score`, `generated_at` |

`ratings` has a unique constraint on (`user_id`, `movie_id`), so each user has at most one rating per movie
and re-rating a movie updates the existing row.

`recommendation_logs` records the model used (`hybrid`, `content` or `collaborative`) and the score of each
item returned by `GET /api/recommendations`, so results can be audited later.

Genres are stored as a JSON list of genre names in `movies.genres_json`.

Account IDs are independent of MovieLens user IDs: the original 100,000 MovieLens ratings are used by the
recommender from `data/u.data` and are not copied into the `ratings` table.

## Entity relationship diagram

```mermaid
erDiagram
    app_users ||--o{ ratings : submits
    app_users ||--o{ recommendation_logs : receives
    movies ||--o{ recommendation_logs : "is recommended in"
    movies ||--o{ ratings : "is rated in"
    app_users {
        int user_id PK
        string name
        string email UK
        string password_hash
        datetime created_at
    }
    movies {
        int movie_id PK
        string title
        string release_date
        text imdb_url
        text genres_json
    }
    ratings {
        int rating_id PK
        int user_id FK
        int movie_id FK
        float rating
        datetime created_at
    }
    recommendation_logs {
        int log_id PK
        int user_id FK
        int movie_id FK
        string model
        float score
        datetime generated_at
    }
```

Reference DDL: `database/schema_sqlite.sql` and `database/schema_mysql.sql`.

## MySQL (optional)

See `database/mysql_setup.sql` for creating the database and user, then set `DATABASE_URL` in `backend/.env`.
