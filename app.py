from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from database import init_db

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app instance
app = FastAPI(
    title="Multi-Stakeholder Sentiment Analysis Web Platform",
    description="Analyze and visualize nuanced stakeholder sentiments towards client companies from news, magazines, blogs, and SNS sources.",
    version="0.1.0"
)

# Allow CORS for development (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database schema at startup
@app.on_event("startup")
def on_startup():
    logger.info("Initializing database schema...")
    init_db()
    logger.info("Database initialized.")

# Health check endpoint
@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Multi-Stakeholder Sentiment Analysis API is running."}

# Include API routers
from api.endpoints import router as api_router
app.include_router(api_router, prefix="/api/v1", tags=["API"])

# TODO: Add authentication, error handlers, and other middleware as needed
