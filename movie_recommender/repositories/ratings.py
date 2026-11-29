from collections.abc import Iterator
import psycopg
from movie_recommender.models import Rating

class RatingRepository:
    def __init__(self, connection: psycopg.Connection):
        self.connection = connection

    def insert_rating(self, rating: Rating) -> None:
        self.connection.execute(
            "INSERT INTO ratings (user_id, movie_id, rating) VALUES (%s, %s, %s) "
            "ON CONFLICT (user_id, movie_id) DO "
            "UPDATE SET rating = EXCLUDED.rating, rated_at = EXCLUDED.rated_at",
            (rating.user_id, rating.movie_id, rating.rating))

    def get_rating(self, user_id: int, movie_id: int) -> Rating | None:
        result = self.connection.execute(
            "SELECT user_id, movie_id, rating, rated_at FROM ratings "
            "WHERE user_id = %s AND movie_id = %s", (user_id, movie_id)).fetchone()

        if result is None:
            return None
        return Rating(*result)

    def get_ratings(self) -> Iterator[tuple]:
        with self.connection.cursor("all_ratings") as cur:
            cur.itersize = 10000
            cur.execute(
                "SELECT user_id, movie_id, rating, rated_at FROM ratings")

            yield from cur

    def get_total_ratings(self) -> int:
        result = self.connection.execute(
            "SELECT COUNT(*) FROM ratings").fetchone()[0]

        return result

    def get_total_rated_movies(self) -> int:
        result = self.connection.execute(
            "SELECT COUNT(DISTINCT movie_id) FROM ratings ",
            "ORDER BY user_id ASC").fetchone()[0]

        return result

    def get_total_users_rated(self) -> int:
        result = self.connection.execute(
            "SELECT COUNT(DISTINCT user_id) FROM ratings").fetchone()[0]

        return result

    def get_average_rating(self, movie_id: int) -> float | None:
        result = self.connection.execute(
            "SELECT AVG(rating) FROM ratings WHERE movie_id = %s",
            (movie_id,)).fetchone()[0]

        if result is None:
            return None
        return float(result)

    def get_user_ratings(self, user_id: int) -> list[tuple]:
        results = self.connection.execute(
            "SELECT user_id, movie_id, rating, rated_at FROM ratings WHERE user_id = %s",
            (user_id,)).fetchall()

        return results