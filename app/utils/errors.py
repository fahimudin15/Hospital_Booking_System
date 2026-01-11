from flask import jsonify
from werkzeug.exceptions import HTTPException
from marshmallow import ValidationError


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        response = jsonify(
            {
                "success": False,
                "message": err.description,
            }
        )
        response.status_code = err.code or 500
        return response

    @app.errorhandler(ValidationError)
    def handle_marshmallow_error(err: ValidationError):
        response = jsonify(
            {
                "success": False,
                "message": "Validation error",
                "errors": err.messages,
            }
        )
        response.status_code = 400
        return response

    @app.errorhandler(Exception)
    def handle_generic_exception(err: Exception):  # pragma: no cover - catch-all
        app.logger.exception(err)
        response = jsonify(
            {
                "success": False,
                "message": "Internal server error",
            }
        )
        response.status_code = 500
        return response
