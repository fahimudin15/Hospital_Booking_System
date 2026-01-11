from flask import Flask

from .config import get_config
from .extensions import db, ma, migrate, jwt
from .utils.errors import register_error_handlers
from .routes import register_blueprints


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)

    config_cls = get_config(config_name)
    app.config.from_object(config_cls)

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # Register blueprints and error handlers
    register_blueprints(app)
    register_error_handlers(app)

    return app
