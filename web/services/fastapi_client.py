import requests


FASTAPI_URL = "http://127.0.0.1:8000"


def check_fastapi():

    response = requests.get(
        f"{FASTAPI_URL}/health",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def analyze_report(
    file_bytes,
    filename,
    content_type=None
):
    """
    Send medical PDF from Flask to FastAPI
    and return the ORIGINAL FastAPI response.
    """

    files = {
        "file": (
            filename,
            file_bytes,
            content_type or "application/pdf"
        )
    }

    response = requests.post(
        f"{FASTAPI_URL}/reports/analyze",
        files=files,
        timeout=300
    )

    response.raise_for_status()

    # IMPORTANT:
    # Return FastAPI response exactly as received.
    return response.json()