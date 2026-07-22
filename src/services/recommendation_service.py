from __future__ import annotations

from sqlalchemy.orm import Session

from recommendation.similar_products.service import SimilarProductService


class RecommendationService:
    """
    Central service that manages all recommendation engines.
    """

    def __init__(self, db: Session):
        self.db = db

        self.similar_product_service = SimilarProductService(db)

    # ---------------------------------------------------
    # Similar Products
    # ---------------------------------------------------

    def get_similar_products(
        self,
        product_id: int,
        top_n: int = 8,
    ):
        return self.similar_product_service.recommend(
            product_id=product_id,
            top_n=top_n,
        )

    # ---------------------------------------------------
    # Placeholder methods (we'll implement later)
    # ---------------------------------------------------

    def get_personalized_recommendations(
        self,
        user_id: int,
        top_n: int = 10,
    ):
        return []

    def get_customers_also_bought(
        self,
        product_id: int,
        top_n: int = 6,
    ):
        return []

    def get_frequently_bought_together(
        self,
        product_id: int,
        top_n: int = 6,
    ):
        return []

    def get_trending_products(
        self,
        category: str | None = None,
        top_n: int = 10,
    ):
        return []

    def get_cross_sell_products(
        self,
        product_id: int,
        top_n: int = 6,
    ):
        return []

    def get_upsell_products(
        self,
        product_id: int,
        top_n: int = 6,
    ):
        return []

    def get_cart_recovery_products(
        self,
        user_id: int,
        top_n: int = 6,
    ):
        return []

    def get_reorder_products(
        self,
        user_id: int,
        top_n: int = 6,
    ):
        return []