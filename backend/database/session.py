from sqlmodel import create_engine, Session
from contextlib import contextmanager
from typing import Generator
from database.models import create_db_and_tables
from config.settings import settings


# Create the database engine
engine = create_db_and_tables()


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Provide a transactional scope around a series of operations."""
    with Session(engine) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


def get_session_override():
    """Override for dependency injection during testing."""
    yield get_session()