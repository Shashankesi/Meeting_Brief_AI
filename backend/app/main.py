import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from .config import settings
from .database import engine, Base, SessionLocal, migrate_schema
from .seeds.sample_meetings import seed_database
from .routers import meetings, chat, annotations, evaluation, experiments, reports, temporal, dataset

# Configure structured application logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)
logger = logging.getLogger("meeting_brief_ai")

# Create all database tables and migrate missing columns
Base.metadata.create_all(bind=engine)
migrate_schema()

# Seed sample research benchmarks
db = SessionLocal()
try:
    seed_database(db)
finally:
    db.close()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction",
    version="1.0.0"
)

# CORS middleware for frontend communication
origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()] if settings.ALLOWED_ORIGINS != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(meetings.router, prefix=settings.API_V1_STR)
app.include_router(chat.router, prefix=settings.API_V1_STR)
app.include_router(annotations.router, prefix=settings.API_V1_STR)
app.include_router(evaluation.router, prefix=settings.API_V1_STR)
app.include_router(experiments.router, prefix=settings.API_V1_STR)
app.include_router(reports.router, prefix=settings.API_V1_STR)
app.include_router(temporal.router, prefix=settings.API_V1_STR)
app.include_router(dataset.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "status": "online",
        "docs_url": "/docs",
        "api_v1": settings.API_V1_STR,
        "health_check": "/health"
    }

@app.get("/health")
@app.get(f"{settings.API_V1_STR}/health")
def health_check():
    """
    Health check endpoint verifying API status, database connectivity, and Whisper availability.
    """
    db_status = "connected"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "disconnected"
        
    try:
        import whisper
        whisper_status = "available"
    except ImportError:
        whisper_status = "unavailable"
        
    is_healthy = db_status == "connected"
    return {
        "status": "healthy" if is_healthy else "degraded",
        "database": db_status,
        "whisper": whisper_status,
        "whisper_model": settings.WHISPER_MODEL,
        "whisper_device": settings.WHISPER_DEVICE,
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT
    }
