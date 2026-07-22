from sklearn.feature_extraction.text import TfidfVectorizer


class ProductVectorizer:

    def __init__(self):

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
        )

    def fit_transform(self, documents):

        return self.vectorizer.fit_transform(documents)

    def transform(self, documents):

        return self.vectorizer.transform(documents)