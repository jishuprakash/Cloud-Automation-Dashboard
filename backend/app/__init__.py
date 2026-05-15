"""Flask application factory."""
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

# Load .env from project root or backend directory
_root = Path(__file__).resolve().parents[2]
load_dotenv(_root / ".env")
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.config import get_config
from app.extensions import db, init_redis
from app.utils.logging_config import configure_logging
from app.utils.error_handlers import register_error_handlers
from app.routes import register_blueprints


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    config = get_config(config_name)
    app.config.from_object(config)

    configure_logging(app.config.get("LOG_LEVEL", "INFO"))
    CORS(app, origins=app.config.get("CORS_ORIGINS", ["*"]))

    db.init_app(app)
    init_redis(app)

    register_error_handlers(app)
    register_blueprints(app)

    with app.app_context():
        data_dir = Path(app.config.get("DATA_DIR", "data"))
        if not data_dir.is_absolute():
            data_dir = Path(app.root_path).parent / data_dir
        data_dir.mkdir(parents=True, exist_ok=True)
        db.create_all()

    return app
