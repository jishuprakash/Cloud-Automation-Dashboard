"""Flask extensions."""
import redis
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
_redis_client = None


def init_redis(app):
    """Initialize Redis client if enabled."""
    global _redis_client
    if not app.config.get("REDIS_ENABLED"):
        _redis_client = None
        return

    try:
        _redis_client = redis.from_url(
            app.config["REDIS_URL"], decode_responses=True
        )
        _redis_client.ping()
    except redis.RedisError:
        _redis_client = None


def get_redis():
    """Return Redis client or None."""
    return _redis_client
