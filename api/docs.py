"""
api/docs.py
Auto-generated API documentation configuration for the Multi-Stakeholder Sentiment Analysis Web Platform.
This file provides custom settings for Swagger UI and Redoc, and can be imported in app.py to apply documentation customization.
"""

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

# Custom OpenAPI schema generation (optional, for branding or metadata)
def custom_openapi(app: FastAPI):
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="Multi-Stakeholder Sentiment Analysis API",
        version="1.0.0",
        description="""
        This API provides endpoints for analyzing and visualizing nuanced stakeholder sentiments towards client companies, extracted from news, magazines, blogs, and SNS sources.\n\n
        **Features:**
        - Automated data collection
        - NLP-based multi-label emotion analysis
        - Trend/issue visualization
        - Real-time alerts and reporting
        - User management and secure authentication
        - REST API for integration
        """,
        routes=app.routes,
    )
    app.openapi_schema = openapi_schema
    return app.openapi_schema

# Helper to apply docs customization in app.py

def configure_docs(app: FastAPI):
    app.openapi = lambda: custom_openapi(app)
    # Optionally, set custom docs URLs (default: /docs, /redoc)
    # FastAPI allows setting docs_url and redoc_url in FastAPI() constructor
    # Example (in app.py):
    # app = FastAPI(docs_url="/api/docs", redoc_url="/api/redoc", ...)

# Usage in app.py:
# from api.docs import configure_docs
# configure_docs(app)

# This file does not define any endpoints itself, but provides configuration utilities for documentation.
