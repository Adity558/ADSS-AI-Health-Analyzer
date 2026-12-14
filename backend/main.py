from fastapi import FastAPI

from backend.routes.reports import (
    router as reports_router
)

# Create FastAPI app
app = FastAPI(
    title="ADSS AI Health Analyzer",
    description=(
        "Backend API for medical report, prescription, "
        "and ADSS analysis."
    ),
    version="1.0.0",
)

# Register routes
app.include_router(reports_router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "ADSS AI Health Analyzer API is running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ADSS AI Health Analyzer",
    }