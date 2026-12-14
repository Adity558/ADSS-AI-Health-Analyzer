from flask import Blueprint, jsonify

from web.services.fastapi_client import check_fastapi

api_bp = Blueprint(
    "api",
    __name__
)

@api_bp.get("/health/fastapi")
def fastapi_health():

    try:

        result = check_fastapi()

        return jsonify({
            "status": "healthy",
            "service": "FastAPI",
            "response": result
        })

    except Exception as error:

        return jsonify({
            "status": "failed",
            "service": "FastAPI",
            "error": str(error)
        }), 500