import psycopg
from movie_recommender.models import Movie

class MovieRepository:
    def __init__(self, connection: psycopg.Connection):
        self.connection = connection

    def add_movie(self, movie: Movie, imdb_id: int) -> int:
        movie_id = self.connection.execute(
            "INSERT INTO MOVIES (title, year) VALUES (%s, %s) RETURNING movie_id",
            (movie.title, movie.year,)).fetchone()[0]
        self.connection.execute(
            "INSERT INTO links (movie_id, imdb_id) VALUES (%s, %s)",
            (movie_id, imdb_id,))
        return movie_id

    def search_movie(self, string: str) -> list[tuple]:
        results = self.connection.execute(
            "SELECT movie_id, title, year FROM movies WHERE title ILIKE %s",
            (f"%{string}%", )).fetchall()

        return results

    def get_total_movies(self) -> int:
        result = self.connection.execute(
            "SELECT COUNT(*) FROM ratings", ).fetchone()[0]

        return result

    def get_movie_by_id(self, movie_id: int) -> Movie | None:
        result = self.connection.execute(
            "SELECT movie_id, title, year FROM movies WHERE movie_id = %s",
            (movie_id,)).fetchone()

        if result is None:
            return None
        return Movie(*result)

    def get_movie_by_imdb_id(self, imdb_id: int) -> Movie | None:
        result = self.connection.execute(
            "SELECT movies.movie_id, movies.title, movies.year FROM movies "
            "JOIN links ON movies.movie_id = links.movie_id WHERE links.imdb_id = %s",
            (imdb_id,)).fetchone()

        if result is None:
            return None
        return Movie(*result)

    def get_imdb_id_by_movie_id(self, movie_id: int) -> int | None:
        result = self.connection.execute(
            "SELECT imdb_id WHERE movie_id = %s", (movie_id,)
        ).fetchone()

        if result is None:
            return None
        return result[0]

    def get_movies(self, limit: int, offset: int) -> list[tuple]:
        results = self.connection.execute(
            "SELECT movie_id, title, year FROM movies "
            "ORDER BY year DESC, movie_id ASC "
            "LIMIT %s OFFSET %s", (limit, offset)
        )

        return results