import os
from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
from app.models import db
from app.common import error_bp, Config
from app.controller import productos_bp, categoria_bp, entrada_bp


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    CORS(app)
    Swagger(app)
    db.init_app(app)

    app.register_blueprint(error_bp)
    app.register_blueprint(productos_bp)
    app.register_blueprint(categoria_bp)
    app.register_blueprint(entrada_bp)

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({"mensaje": "API funcionando correctamente"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "").lower() == "true",
    )