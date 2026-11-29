import psycopg
from movie_recommender.models import Tag

class TagRepository:
    def __init__(self, connection: psycopg.Connection):
        self.connection = connection

    def add_tag(self, tag: Tag) -> None:
        self.connection.execute(
            "INSERT INTO tags (user_id, movie_id, tag) VALUES (%s, %s, %s) "
            "ON CONFLICT (user_id, movie_id, tag) DO NOTHING",
            (tag.user_id, tag.movie_id, tag.tag))

    def remove_tag_from_movie(self, movie_id: int, tag: str) -> None:
        self.connection.execute(
            "DELETE FROM tags WHERE movie_id = %s AND tag = %s",
            (movie_id, tag)
        )

    def remove_movietag_by_user(self, user_id: int, movie_id: int, tag: str) -> None:
        self.connection.execute(
            "DELETE FROM tags WHERE user_id = %s AND movie_id = %s AND tag = %s",
            (user_id, movie_id, tag)
        )

    def get_all_tags_by_user(self, user_id: int) -> list[tuple]:
        results = self.connection.execute(
            "SELECT user_id, movie_id, tag, tagged_at FROM tags "
            "WHERE user_id = %s",
            (user_id,)).fetchall()

        return results
    
    def get_movietags_by_user(self, user_id: int, movie_id: int) -> list[tuple]:
        results = self.connection.execute(
            "SELECT user_id, movie_id, tag, tagged_at FROM tags "
            "WHERE user_id = %s AND movie_id = %s",
            (user_id, movie_id)).fetchall()

        return results

    def get_tags_of_movie(self, movie_id: int) -> list[tuple]:
        results = self.connection.execute(
            "SELECT user_id, movie_id, tag, tagged_at FROM tags "
            "WHERE movie_id = %s",
            (movie_id,)).fetchall()

        return results