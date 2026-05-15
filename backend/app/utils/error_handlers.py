"""Global error handlers."""
from flask import jsonify
from werkzeug.exceptions import HTTPException

from app.utils.logging_config import get_logger

logger = get_logger(__name__)


def register_error_handlers(app):
    """Register application-wide error handlers."""

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        logger.warning(
            "http_error",
            status_code=error.code,
            description=error.description,
        )
        return (
            jsonify(
                {
                    "error": error.name,
                    "message": error.description,
                    "status_code": error.code,
                }
            ),
            error.code,
        )

    @app.errorhandler(Exception)
    def handle_generic_exception(error: Exception):
        logger.exception("unhandled_exception", error=str(error))
        return (
            jsonify(
                {
                    "error": "Internal Server Error",
                    "message": "An unexpected error occurred.",
                    "status_code": 500,
                }
            ),
            500,
        )
