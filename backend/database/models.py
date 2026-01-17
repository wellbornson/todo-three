from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, Union
import json
from sqlalchemy import create_engine as sqlalchemy_create_engine
from sqlmodel import Session


class TaskBase(SQLModel):
    """Base model for Task with common fields."""
    user_id: str = Field()
    title: str = Field()
    description: Optional[str] = Field(default=None)
    completed: bool = Field(default=False)


class Task(TaskBase, table=True):
    """Task model representing a todo item."""
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ConversationBase(SQLModel):
    """Base model for Conversation with common fields."""
    user_id: str = Field()


class Conversation(ConversationBase, table=True):
    """Conversation model representing a conversation thread."""
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MessageBase(SQLModel):
    """Base model for Message with common fields."""
    user_id: str = Field()
    conversation_id: UUID = Field()
    role: str = Field()
    content: str = Field()


class Message(MessageBase, table=True):
    """Message model representing individual messages in a conversation."""
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Helper functions for handling JSON fields
def serialize_list(items):
    """Serialize a list to a JSON string."""
    if not items:
        return None
    return json.dumps(items)


def deserialize_list(json_str):
    """Deserialize a JSON string to a list."""
    if not json_str:
        return []
    return json.loads(json_str)


# Create database engine
def create_db_and_tables():
    """Create database tables."""
    from config.settings import settings
    engine = sqlalchemy_create_engine(settings.database_url, echo=(settings.app_env == "development"))
    SQLModel.metadata.create_all(engine)
    return engine