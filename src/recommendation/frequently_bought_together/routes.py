from flask import Blueprint, jsonify

from database.database import SessionLocal

from recommendation.frequently_bought_together.recommendation_service import (
    FrequentlyBoughtService,
)

frequently_bought_blueprint = Blueprint(
    "frequently_bought",
    __name__,
)

service = None


def get_service():

    global service

    if service is None:

        db = SessionLocal()

        service = FrequentlyBoughtService(db)

    return service


@frequently_bought_blueprint.route(
    "/recommendations/frequently-bought/<int:product_id>",
    methods=["GET"],
)
def frequently_bought(product_id):

    recommendations = get_service().recommend(
        product_id
    )

    return jsonify(recommendations)