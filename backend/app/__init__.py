from flask import Flask

from app.api.hunting import bp as hunting_bp
from app.api.iocs import bp as iocs_bp
from app.api.mitre import bp as mitre_bp
from app.api.threats import bp as threats_bp


def create_app():
    app = Flask(__name__)
    for bp in (threats_bp, iocs_bp, mitre_bp, hunting_bp):
        app.register_blueprint(bp)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app

