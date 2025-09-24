import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool
from contextlib import contextmanager

from models.db_models import Base

from config import config

# Load database URL from config
database_url = config.DATABASE_URL

# Create SQLAlchemy engine
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=3600,
    poolclass=NullPool  # For dev; use default pool in production
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency for FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Context manager for scripts/background jobs
@contextmanager
def db_session():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise
    finally:
        db.close()

# Create all tables (for initial setup; in production use Alembic for migrations)
def init_db():
    import models.db_models  # Ensure all models are imported
    Base.metadata.create_all(bind=engine)
