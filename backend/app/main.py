import sys
from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware


# Add clean project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from app.database.connection import engine

from app.routes.auth import router as auth_router
from app.routes.dashboard import router as dashboard_router
from app.routes.analysis import router as analysis_router
from app.routes.confidence import router as confidence_router
from app.routes.uncertainty import router as uncertainty_router
from app.routes.evaluation import router as evaluation_router


app = FastAPI(
    title="Chest X-Ray Multimodal RAG System",
    description="Backend API for Chest X-Ray analysis and radiologist assistance",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(analysis_router)
app.include_router(confidence_router)
app.include_router(uncertainty_router)
app.include_router(evaluation_router)


@app.get("/")
def home():
    return {
        "message": "Chest X-Ray RAG Backend is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Chest X-Ray RAG System"
    }


@app.get("/health/database")
def database_health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "success",
        "database": "PostgreSQL",
        "connection": "Working"
    }