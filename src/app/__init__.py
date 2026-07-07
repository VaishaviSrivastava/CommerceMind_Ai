from __future__ import annotations

from flask import Flask, jsonify

from api import register_blueprints
from config import get_settings
from database.schema_sync import sync_database_schema
from utils.auth_middleware import init_auth


def create_app() -> Flask:
    settings = get_settings()

    app = Flask(__name__)
    app.config["APP_NAME"] = settings.app_name
    app.config["ENV"] = settings.app_env
    app.config["DEBUG"] = settings.app_debug

    sync_database_schema()
    init_auth(app)
    register_blueprints(app)

    @app.get("/health")
    def healthcheck():
        return jsonify(
            {
                "app_name": settings.app_name,
                "environment": settings.app_env,
                "status": "ok",
            }
        ), 200

    return app
