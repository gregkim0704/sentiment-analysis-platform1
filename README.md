# Multi-Stakeholder Sentiment Analysis Web Platform

## Overview
A production-ready web application for analyzing and visualizing nuanced stakeholder sentiments towards client companies, extracted from news, magazines, blogs, and SNS sources. The platform supports automated data collection, NLP-based multi-label emotion analysis, trend/issue visualization, real-time alerts, reporting, user management, and REST API exposure.

---

## Features
- **Automated Web Crawling**: Collects news, magazine, blog, and SNS content from configurable sources.
- **Advanced NLP Pipeline**: Named entity recognition, stakeholder mapping, keyword extraction, and text pre-processing.
- **Multi-Label Sentiment Analysis**: Fine-grained emotion detection (e.g., 신뢰, 불안, 기대, 만족, 분노, etc.) per stakeholder and company.
- **Interactive Dashboard**: Live emotion trends, event analysis, stakeholder breakdowns using Streamlit and Plotly.
- **Real-Time Alerts**: Anomaly detection and notifications for significant sentiment shifts.
- **Automated Reporting**: Scheduled summary reports via email.
- **User Authentication**: Secure JWT-based access with role-based permissions.
- **RESTful API**: CRUD operations and data retrieval, with auto-generated Swagger/Redoc docs.

---

## File Structure
```
project_root/
├── app.py                       # FastAPI application entry point
├── crawler.py                   # Automated web crawler for multi-source content
├── nlp_pipeline.py              # Entity extraction, stakeholder mapping, and text pre-processing
├── sentiment_model.py           # ML/NLP model inference and training logic
├── dashboard.py                 # Streamlit/Plotly Dash dashboard for live analytics & visualization
├── notifications.py             # Real-time alerting, anomaly detection, and email report generation
├── api/
│   ├── __init__.py
│   ├── endpoints.py             # REST API endpoints for integration and client access
│   └── docs.py                  # Auto-generated API documentation (Swagger, Redoc)
├── models/
│   ├── __init__.py
│   └── db_models.py             # ORM models for Users, Companies, Articles, Emotions, Stakeholders, Events
├── database.py                  # Database connection and initialization
├── auth.py                      # User authentication (JWT/bcrypt)
├── config.py                    # Environment configuration
├── requirements.txt             # All dependencies listed here
└── README.md                    # Basic documentation and usage
```

---

## Setup & Installation

1. **Clone the repository**
```bash
git clone <repo_url>
cd <repo_dir>
```

2. **Create and activate a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Download spaCy Korean model**
```bash
python -m spacy download ko_core_news_lg
```

5. **Configure environment variables**
- Copy `.env.example` to `.env` and fill in required values (DB connection, secret keys, etc.)

---

## Running the Application

### 1. Start FastAPI Backend
```bash
uvicorn app:app --reload
```
- Access API docs at: http://localhost:8000/docs or /redoc

### 2. Run the Dashboard
```bash
streamlit run dashboard.py
```

### 3. (Optional) Run the Crawler Manually
```bash
python crawler.py
```

---

## Main Components
- **app.py**: FastAPI entry point, includes API routing and middleware.
- **crawler.py**: Collects articles from various sources and stores them in the database.
- **nlp_pipeline.py**: Handles text pre-processing, entity extraction, and stakeholder mapping.
- **sentiment_model.py**: Loads and applies the ML/NLP model for multi-label sentiment analysis.
- **dashboard.py**: Provides interactive analytics and visualization.
- **notifications.py**: Manages anomaly detection and sends notifications/reports.
- **api/endpoints.py**: Defines REST API endpoints for CRUD and data access.
- **models/db_models.py**: SQLAlchemy ORM models for all core entities.
- **auth.py**: JWT authentication and user management.
- **config.py**: Loads environment and app configuration.
- **database.py**: Sets up the database connection and session.

---

## Testing
- (Recommended) Use `pytest` for automated testing.
- Manual testing via API docs (Swagger UI) and dashboard.

---

## Notes
- For production, consider using Gunicorn and a process manager.
- Celery can be used for scalable background jobs and periodic reporting.
- Alembic is recommended for database migrations.

---

## License
MIT License (or specify your own)

## Contact & Contributions
- Please open issues or pull requests for bug reports, feature requests, or contributions.
