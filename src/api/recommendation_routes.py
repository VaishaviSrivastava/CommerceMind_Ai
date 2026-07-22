from __future__ import annotations

from flask import Blueprint, jsonify

from database.database import SessionLocal
from services.recommendation_service import RecommendationService

recommendation_blueprint = Blueprint(
    "recommendations",
    __name__,
    url_prefix="/recommendations",
)


@recommendation_blueprint.get("/similar/<int:product_id>")
def similar_products(product_id: int):

    with SessionLocal() as db:

        recommendations = RecommendationService(db).get_similar_products(
            product_id=product_id,
            top_n=8,
        )

        return jsonify(recommendations)