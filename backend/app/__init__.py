from flask import Flask

from app.api.iocs import bp as iocs_bp
from app.api.threats import bp as threats_bp


def create_app():
    app = Flask(__name__)
    app.register_blueprint(threats_bp)
    app.register_blueprint(iocs_bp)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
