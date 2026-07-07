from flask import Flask

from api.auth_routes import auth_blueprint
from api.order_routes import order_blueprint
from api.product_routes import product_blueprint


def register_blueprints(app: Flask):

    app.register_blueprint(auth_blueprint)

    app.register_blueprint(product_blueprint)

    app.register_blueprint(order_blueprint)
