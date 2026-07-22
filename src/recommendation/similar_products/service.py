from __future__ import annotations

from sqlalchemy.orm import Session

from database.models import Product

from recommendation.similar_products.feature_builder import ProductFeatureBuilder
from recommendation.similar_products.vectorizer import ProductVectorizer
from recommendation.similar_products.similarity_engine import SimilarityEngine


class SimilarProductService:

    _initialized = False
    _products = []
    _product_index = {}
    _engine = None

    def __init__(self, db: Session):

        self.db = db

        if not SimilarProductService._initialized:

            print("Building Similar Product Model...")

            products = (
                db.query(Product)
                .filter(Product.is_active == True)
                .all()
            )

            documents = ProductFeatureBuilder.build_many(products)

            vectorizer = ProductVectorizer()

            tfidf_matrix = vectorizer.fit_transform(documents)

            engine = SimilarityEngine()
            engine.build(tfidf_matrix)

            SimilarProductService._products = products

            SimilarProductService._product_index = {
                product.id: index
                for index, product in enumerate(products)
            }

            SimilarProductService._engine = engine

            SimilarProductService._initialized = True

            print("Model Ready.")

        self.products = SimilarProductService._products
        self.product_index = SimilarProductService._product_index
        self.engine = SimilarProductService._engine

    def recommend(
        self,
        product_id: int,
        top_n: int = 8,
    ):

        if product_id not in self.product_index:
            return []

        idx = self.product_index[product_id]

        similar_products = self.engine.get_similar_products(
            idx,
            top_n,
        )

        recommendations = []

        for product_index, similarity_score in similar_products:

            product = self.products[product_index]

            recommendations.append(
                {
                    "product_id": product.id,
                    "product_name": product.name,
                    "brand": product.brand,
                    "category": product.category,
                    "sub_category": product.sub_category,
                    "price": float(product.price),
                    "rating": float(product.rating or 0),
                    "image_urls": product.image_urls,
                    "score": round(float(similarity_score), 4),
                }
            )
        print("\nSimilar Products:\n")

        for recommendation in recommendations:
            print(
                recommendation["product_name"],
                "->",
                recommendation["score"],
            )
        return recommendations