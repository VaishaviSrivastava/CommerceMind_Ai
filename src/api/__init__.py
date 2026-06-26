from __future__ import annotations

from flask import Flask

from api.auth_routes import auth_blueprint


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(auth_blueprint)
