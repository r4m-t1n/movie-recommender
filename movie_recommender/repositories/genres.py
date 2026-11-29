import psycopg
from movie_recommender.models import Genre

class GenreRepository:
    def __init__(self, connection: psycopg.Connection):
        self.connection = connection

    def add_genre(self, genre: Genre) -> None:
        self.connection.execute(
            "INSERT INTO genres (movie_id, genre) VALUES (%s, %s) "
            "ON CONFLICT (movie_id, genre) DO NOTHING",
            (genre.movie_id, genre.genre))

    def remove_genre_from_movie(self, movie_id: int, genre: str) -> None:
        self.connection.execute(
            "DELETE FROM genres WHERE movie_id = %s AND genre = %s",
            (movie_id, genre)
        )

    def get_genres_by_movie(self, movie_id: int) -> list[str]:
        results = self.connection.execute(
            "SELECT genre FROM genres "
            "WHERE movie_id = %s "
            "ORDER BY genre",
            (movie_id,)).fetchall()

        return [result[0] for result in results]


    def get_movies_by_genre(self, genre: str) -> list[int]:
        results = self.connection.execute(
            "SELECT movie_id FROM genres "
            "WHERE genre = %s "
            "ORDER BY movie_id",
            (genre,)).fetchall()

        return [result[0] for result in results]