from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from marshmallow import ValidationError
from flask_marshmallow import Marshmallow


db = SQLAlchemy()
ma = Marshmallow()
migrate = Migrate()
jwt = JWTManager()


@jwt.invalid_token_loader
def invalid_token_callback(reason):  # pragma: no cover - simple wiring
    return {"message": "Invalid token", "details": reason}, 401


@jwt.unauthorized_loader
def missing_token_callback(reason):  # pragma: no cover - simple wiring
    return {"message": "Missing token", "details": reason}, 401


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):  # pragma: no cover - simple wiring
    return {"message": "Token has expired"}, 401


def handle_validation_error(err: ValidationError):  # pragma: no cover - wiring
    return {"message": "Validation error", "errors": err.messages}, 400
