import numpy as np
from scipy.sparse.linalg import norm
from scipy.sparse import csr_matrix, diags

from movie_recommender import db
from movie_recommender.models import Movie
from movie_recommender.repositories.movies import MovieRepository
from movie_recommender.repositories.ratings import RatingRepository

class CosineSimilarity:
    __instance__ = None

    def __new__(cls):
        if cls.__instance__ is None:
            cls.__instance__ = super().__new__()

        return cls.__instance__

    def __init__(self):
        if getattr(self, "__initialized__", False):
            return

        with db.connect() as conn:
            rating_rep = RatingRepository(conn)
    
            n = rating_rep.get_total_ratings()
    
            users_arr = np.empty(n, dtype=np.int64)
            movies_arr = np.empty(n, dtype=np.int64)
            ratings_arr = np.empty(n, dtype=np.float32)
    
            for i, (user_id, movie_id, rating, _) in enumerate(rating_rep.get_ratings()):
                users_arr[i] = user_id
                movies_arr[i] = movie_id
                ratings_arr[i] = rating
    
        self.user_ids_unique, user_idx = np.unique(users_arr, return_inverse=True)
        self.movie_ids_unique, movie_idx = np.unique(movies_arr, return_inverse=True)
    
        ratings_mat = csr_matrix(
            (ratings_arr, (user_idx, movie_idx)),
            shape=(len(self.user_ids_unique), len(self.movie_ids_unique)), dtype=np.float32)
    
        norms = norm(ratings_mat, axis=0)
        self.ratings_norm = ratings_mat @ diags(1.0 / norms, dtype=np.float32)

        self.__initialized__ = True

    def predict(self, title: str, top_k: int = 10) -> list[Movie]:
        if top_k < 1:
            raise ValueError("top_k must be greater than 0")

        with db.connect() as conn:
            movie_rep = MovieRepository(conn)
            searched_movies = movie_rep.search_movie(title)

            if not searched_movies:
                return searched_movies

            first_movie = Movie(*searched_movies[0])
            col = np.searchsorted(self.movie_ids_unique, first_movie.movie_id)
        
            v = self.ratings_norm[:, col].toarray().ravel()
            scores = self.ratings_norm.T @ v
        
            scores[col] = 0
            top = np.argsort(-scores)[:top_k]
            top_ids = self.movie_ids_unique[top]

            predicted_list = [
                movie_rep.get_movie_by_id(top_id) for top_id in top_ids
            ]

            return predicted_list