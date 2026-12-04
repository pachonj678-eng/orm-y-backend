import os
import logging
from flask import Blueprint, jsonify
from werkzeug.exceptions import HTTPException

class Config:
    SQLALCHEMY_DATABASE_URI = (
        os.getenv("DATABASE_URL")
        or os.getenv("MYSQL_URL")
        or "mysql+pymysql://root:@localhost/db_products"
    )
    if SQLALCHEMY_DATABASE_URI.startswith("mysql://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace(
            "mysql://", "mysql+pymysql://", 1
        )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SWAGGER = {
        'title': 'API de Productos - SENA ADSO',
        'uiversion': 3
    }

error_bp = Blueprint('error_bp', __name__)

@error_bp.app_errorhandler(HTTPException)
def http_error(error):
    return jsonify({
        "error": error.name,
        "mensaje": error.description
    }), error.code

@error_bp.app_errorhandler(500)
def internal_error(error):
    logging.getLogger(__name__).exception("Error interno de la API", exc_info=error)
    return jsonify({
        "error": "Error interno del servidor",
        "mensaje": "Ocurrió un error inesperado."
    }), 500