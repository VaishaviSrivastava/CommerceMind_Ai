from flask import Flask

from recommendation.frequently_bought_together.routes import (
    frequently_bought_blueprint,
)
from api.auth_routes import auth_blueprint
from api.order_routes import order_blueprint
from api.product_routes import product_blueprint
from api.recommendation_routes import recommendation_blueprint

def register_blueprints(app: Flask):

    app.register_blueprint(auth_blueprint)

    app.register_blueprint(product_blueprint)

    app.register_blueprint(order_blueprint)

    app.register_blueprint(recommendation_blueprint)

    app.register_blueprint(frequently_bought_blueprint)