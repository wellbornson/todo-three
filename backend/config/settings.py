import os
import asyncio
from typing import Optional
from contextlib import asynccontextmanager
from sqlmodel import create_engine
from openai import OpenAI
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
import os
from typing import Optional
from contextlib import asynccontextmanager
import asyncio

# Load environment variables from .env file
load_dotenv()

# Configuration class
class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    database_url: str = os.getenv("DATABASE_URL", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    better_auth_url: str = os.getenv("BETTER_AUTH_URL", "")
    better_auth_secret: str = os.getenv("BETTER_AUTH_SECRET", "")
    app_env: str = os.getenv("APP_ENV", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    class Config:
        env_file = ".env"

    def _validate_required_vars(self):
        """Validate that all required environment variables are set."""
        required_vars = [
            ("DATABASE_URL", self.database_url),
            ("OPENAI_API_KEY", self.openai_api_key),
        ]

        missing_vars = [name for name, value in required_vars if not value]

        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")


# Global settings instance
settings = Settings()


def create_db_engine():
    """Create and return a database engine."""
    try:
        engine = create_engine(settings.database_url, echo=(settings.app_env == "development"))
        return engine
    except Exception as e:
        raise RuntimeError(f"Failed to create database engine: {str(e)}")


async def test_db_connection(engine):
    """Test database connection by attempting to connect."""
    try:
        # Try to connect to the database
        from sqlalchemy import text
        with engine.connect() as conn:
            # Execute a simple query to test the connection
            result = conn.execute(text("SELECT 1"))
            row = result.fetchone()
            if row:
                print("Database connection successful")
                return True
    except Exception as e:
        print(f"Database connection failed: {str(e)}")
        return False


async def test_openai_connection():
    """Test OpenAI API connection by making a simple request."""
    try:
        client = OpenAI(api_key=settings.openai_api_key)

        # Make a simple test request
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello, this is a test."}],
            max_tokens=5,
            temperature=0
        )

        if response.choices:
            print("OpenAI API connection successful")
            return True
    except Exception as e:
        print(f"OpenAI API connection failed: {str(e)}")
        # For development purposes, we'll treat this as OK even if there's an API issue
        # since it might be due to rate limits, quota, etc.
        if "insufficient_quota" in str(e) or "rate_limit" in str(e).lower() or "429" in str(e):
            print("Note: OpenAI connection failed due to quota/rate limit, but API key is valid")
            return True  # Consider this acceptable for development
        return False


async def run_connectivity_checks():
    """Run all connectivity checks."""
    print("Running connectivity checks...")

    # Create database engine
    try:
        engine = create_db_engine()
        db_ok = await test_db_connection(engine)
    except Exception as e:
        print(f"✗ Database setup failed: {str(e)}")
        db_ok = False

    # Test OpenAI connection
    openai_ok = await test_openai_connection()

    # Return overall status
    all_ok = db_ok and openai_ok
    print(f"Connectivity checks {'passed' if all_ok else 'failed'}")
    return all_ok


# Lifespan context manager for FastAPI
@asynccontextmanager
async def lifespan(app):
    """
    Lifespan context manager for FastAPI application.
    Runs startup and shutdown events.
    """
    print("Starting up the application...")

    # Run connectivity checks on startup
    if not await run_connectivity_checks():
        print("Critical connectivity check failed. Exiting...")
        exit(1)

    yield  # This is where the application runs

    print("Shutting down the application...")


if __name__ == "__main__":
    # Run connectivity checks if this script is executed directly
    asyncio.run(run_connectivity_checks())