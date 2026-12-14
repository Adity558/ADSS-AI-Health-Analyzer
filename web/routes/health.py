from flask import Blueprint, jsonify
from web.database.mongodb import db

health_bp = Blueprint(
    "health",
    __name__
)

@health_bp.get("/health")
def health():

    return jsonify({
        "status": "healthy",
        "service": "flask web application"
    })

@health_bp.get("/health/mongodb")
def mongo_health():

    try:

        db.command("ping")

        return jsonify({
            "status": "healthy",
            "service": "MongoDB",
            "database": "health_analyzer"
        })

    except Exception as error:
        
        return jsonify({
            "status": "failed",
            "service": "MongoDB",
            "error": str(error)
        }), 500
