"""API key authentication decorator."""
from functools import wraps

from flask import current_app, jsonify, request


def require_api_key(f):
    """Require valid API key in X-API-Key header for protected routes."""

    @wraps(f)
    def decorated(*args, **kwargs):
        configured_key = current_app.config.get("API_KEY", "")
        if not configured_key:
            return f(*args, **kwargs)

        provided = request.headers.get("X-API-Key", "")
        if provided != configured_key:
            return (
                jsonify(
                    {
                        "error": "Unauthorized",
                        "message": "Invalid or missing API key.",
                        "status_code": 401,
                    }
                ),
                401,
            )
        return f(*args, **kwargs)

    return decorated
