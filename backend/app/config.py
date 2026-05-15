"""Application configuration."""
import os
from pathlib import Path


def _resolve_database_url() -> str:
    """Resolve SQLite paths relative to the backend directory."""
    url = os.getenv("DATABASE_URL", "sqlite:///data/app.db")
    if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
        rel = url.replace("sqlite:///", "", 1)
        if rel != ":memory:" and not Path(rel).is_absolute():
            backend_dir = Path(__file__).resolve().parents[1]
            abs_path = (backend_dir / rel).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{abs_path.as_posix()}"
    return url


class BaseConfig:
    """Base configuration shared across environments."""

    APP_NAME = os.getenv("APP_NAME", "Cloud Automation Platform")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_DATABASE_URI = _resolve_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:3000,http://localhost:5173"
        ).split(",")
        if origin.strip()
    ]
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_ENABLED = os.getenv("REDIS_ENABLED", "false").lower() == "true"
    METRICS_ENABLED = os.getenv("METRICS_ENABLED", "true").lower() == "true"
    API_KEY = os.getenv("API_KEY", "")
    DATA_DIR = Path(os.getenv("DATA_DIR", "data"))


class DevelopmentConfig(BaseConfig):
    """Development configuration."""

    DEBUG = True
    ENV = "development"


class ProductionConfig(BaseConfig):
    """Production configuration."""

    DEBUG = False
    ENV = "production"


class TestingConfig(BaseConfig):
    """Testing configuration."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


_CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(name: str | None = None):
    """Return configuration class for the given environment name."""
    env = name or os.getenv("APP_ENV", "development")
    return _CONFIG_MAP.get(env, DevelopmentConfig)
