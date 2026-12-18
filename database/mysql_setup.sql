-- Optional: create a MySQL database and user for the project (run as a MySQL admin user).
-- Replace the password before use.
CREATE DATABASE IF NOT EXISTS movie_recommender CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'movie_user'@'localhost' IDENTIFIED BY 'change-this-password';
GRANT ALL PRIVILEGES ON movie_recommender.* TO 'movie_user'@'localhost';
FLUSH PRIVILEGES;

-- Then set this in backend/.env and restart the API (tables are created on startup):
-- DATABASE_URL=mysql+pymysql://movie_user:change-this-password@localhost:3306/movie_recommender
