from sklearn.metrics.pairwise import cosine_similarity


class SimilarityEngine:

    def __init__(self):

        self.similarity_matrix = None

    def build(self, tfidf_matrix):

        self.similarity_matrix = cosine_similarity(tfidf_matrix)

    def get_similar_products(
        self,
        product_index: int,
        top_n: int = 10,
    ):

        scores = list(
            enumerate(
                self.similarity_matrix[product_index]
            )
        )

        scores.sort(
            key=lambda x: x[1],
            reverse=True,
        )

        scores = scores[1:]

        return scores[:top_n]