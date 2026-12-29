from flask import Flask

from app.api.threats import bp


def create_app():
    app = Flask(__name__)
    app.register_blueprint(bp)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
