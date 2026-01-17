"""
Database migration setup using SQLModel's approach.
Since SQLModel doesn't have built-in migration support like SQLAlchemy's Alembic,
we'll implement a simple migration system that creates tables on startup.
"""

from sqlmodel import SQLModel
from .models import Task, Conversation, Message
from ..config.settings import settings
from sqlmodel import create_engine


def create_db_and_tables():
    """Create database tables if they don't exist."""
    engine = create_engine(settings.database_url, echo=(settings.app_env == "development"))
    
    # This will create all tables defined in the models
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_db_and_tables()