from sqlmodel import Session, select, update
from typing import List, Optional
from uuid import UUID
from database.models import Task, Conversation, Message, TaskBase, ConversationBase, MessageBase
from datetime import datetime


def create_task(session: Session, task_data: TaskBase) -> Task:
    """Create a new task in the database."""
    task = Task.from_orm(task_data) if hasattr(Task, 'from_orm') else Task(**task_data.dict())
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def get_task_by_id(session: Session, task_id: UUID, user_id: str) -> Optional[Task]:
    """Get a task by its ID for a specific user."""
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    return session.exec(statement).first()


def get_tasks_by_user(session: Session, user_id: str, status: str = "all", limit: int = 10) -> List[Task]:
    """Get tasks for a specific user with optional filtering."""
    statement = select(Task).where(Task.user_id == user_id)
    
    if status == "completed":
        statement = statement.where(Task.completed == True)
    elif status == "pending":
        statement = statement.where(Task.completed == False)
    
    statement = statement.limit(limit).order_by(Task.created_at.desc())
    return session.exec(statement).all()


def update_task(session: Session, task_id: UUID, user_id: str, task_data: dict) -> Optional[Task]:
    """Update a task by its ID for a specific user."""
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    task = session.exec(statement).first()
    
    if not task:
        return None
    
    # Update task fields
    for field, value in task_data.items():
        if hasattr(task, field):
            setattr(task, field, value)
    
    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def delete_task(session: Session, task_id: UUID, user_id: str) -> bool:
    """Delete a task by its ID for a specific user."""
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    task = session.exec(statement).first()
    
    if not task:
        return False
    
    session.delete(task)
    session.commit()
    return True


def create_conversation(session: Session, conversation_data: ConversationBase) -> Conversation:
    """Create a new conversation in the database."""
    conversation = Conversation.from_orm(conversation_data) if hasattr(Conversation, 'from_orm') else Conversation(**conversation_data.dict())
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


def get_conversation_by_id(session: Session, conversation_id: UUID, user_id: str) -> Optional[Conversation]:
    """Get a conversation by its ID for a specific user."""
    statement = select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id)
    return session.exec(statement).first()


def get_conversations_by_user(session: Session, user_id: str, limit: int = 20) -> List[Conversation]:
    """Get conversations for a specific user."""
    statement = select(Conversation).where(Conversation.user_id == user_id).limit(limit).order_by(Conversation.created_at.desc())
    return session.exec(statement).all()


def create_message(session: Session, message_data: MessageBase) -> Message:
    """Create a new message in the database."""
    message = Message.from_orm(message_data) if hasattr(Message, 'from_orm') else Message(**message_data.dict())
    session.add(message)
    session.commit()
    session.refresh(message)
    return message


def get_messages_by_conversation(session: Session, conversation_id: UUID, user_id: str, limit: int = 50) -> List[Message]:
    """Get messages for a specific conversation and user."""
    statement = select(Message).where(
        Message.conversation_id == conversation_id,
        Message.user_id == user_id
    ).limit(limit).order_by(Message.created_at.asc())
    return session.exec(statement).all()


def get_recent_messages(session: Session, user_id: str, limit: int = 10) -> List[Message]:
    """Get recent messages for a specific user."""
    statement = select(Message).where(Message.user_id == user_id).limit(limit).order_by(Message.created_at.desc())
    return session.exec(statement).all()


def update_task_completion(session: Session, task_id: UUID, user_id: str, completed: bool) -> Optional[Task]:
    """Update the completion status of a task."""
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    task = session.exec(statement).first()
    
    if not task:
        return None
    
    task.completed = completed
    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
    session.refresh(task)
    return task