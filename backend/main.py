"""
FastAPI application for the AI-Powered Todo Chatbot
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime
import json

from config.settings import lifespan
from database.session import get_session
from database.crud import (
    get_conversation_by_id, create_conversation, get_messages_by_conversation,
    create_message, get_tasks_by_user, get_conversations_by_user
)
from database.models import ConversationBase, MessageBase
from agents.todo_agent import get_todo_agent
from mcp_server.server import get_mcp_server


# Initialize FastAPI app with lifespan
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="API for the AI-Powered Todo Chatbot",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ToolCall(BaseModel):
    name: str
    arguments: Dict[str, Any]
    result: Dict[str, Any]


class ChatResponse(BaseModel):
    success: bool
    data: Dict[str, Any]
    message: str


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "AI-Powered Todo Chatbot API is running!"}


@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: str, request: ChatRequest):
    """
    Main chat endpoint for natural language interactions with the AI agent.
    
    Args:
        user_id: The authenticated user's ID
        request: Chat request containing the message and optional conversation_id
        
    Returns:
        ChatResponse with conversation details and AI response
    """
    try:
        with get_session() as session:
            # Get or create conversation
            conversation = None
            if request.conversation_id:
                # Validate UUID
                try:
                    conv_uuid = UUID(request.conversation_id)
                    conversation = get_conversation_by_id(session, conv_uuid, user_id)
                except ValueError:
                    raise HTTPException(status_code=400, detail="Invalid conversation ID format")
            
            # If no existing conversation or it doesn't exist, create a new one
            if not conversation:
                conversation_data = ConversationBase(user_id=user_id)
                conversation = create_conversation(session, conversation_data)
            
            # Create user message in the database
            user_message_data = MessageBase(
                user_id=user_id,
                conversation_id=conversation.id,
                role="user",
                content=request.message
            )
            user_message = create_message(session, user_message_data)
            
            # Get the AI agent and process the message
            agent = get_todo_agent()
            ai_response = agent.process_message(user_id, str(conversation.id), request.message)
            
            # Create AI message in the database
            ai_message_data = MessageBase(
                user_id=user_id,
                conversation_id=conversation.id,
                role="assistant",
                content=ai_response
            )
            ai_message = create_message(session, ai_message_data)
            
            # Prepare response
            response_data = {
                "conversation_id": str(conversation.id),
                "response": ai_response,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            return ChatResponse(
                success=True,
                data=response_data,
                message="Message processed successfully"
            )
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log the error and return a user-friendly message
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/api/{user_id}/conversations/{conversation_id}")
async def get_conversation_history(user_id: str, conversation_id: str):
    """
    Retrieve conversation history for a specific conversation.
    
    Args:
        user_id: The authenticated user's ID
        conversation_id: UUID of the conversation
        
    Returns:
        Conversation history with messages
    """
    try:
        with get_session() as session:
            # Validate UUID
            try:
                conv_uuid = UUID(conversation_id)
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid conversation ID format")
            
            # Verify conversation belongs to user
            conversation = get_conversation_by_id(session, conv_uuid, user_id)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            # Get messages for this conversation
            messages = get_messages_by_conversation(session, conv_uuid, user_id, limit=50)
            
            # Format response
            message_list = []
            for msg in messages:
                message_list.append({
                    "id": str(msg.id),
                    "role": msg.role,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat()
                })
            
            return {
                "success": True,
                "data": {
                    "conversation": {
                        "id": str(conversation.id),
                        "user_id": conversation.user_id,
                        "created_at": conversation.created_at.isoformat(),
                        "updated_at": conversation.updated_at.isoformat()
                    },
                    "messages": message_list
                },
                "message": "Conversation history retrieved successfully"
            }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error retrieving conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/conversations")
async def get_user_conversations(user_id: str):
    """
    Retrieve a list of all conversations for a user.
    
    Args:
        user_id: The authenticated user's ID
        
    Returns:
        List of user's conversations
    """
    try:
        with get_session() as session:
            conversations = get_conversations_by_user(session, user_id, limit=20)
            
            conversation_list = []
            for conv in conversations:
                # Get the last message in each conversation for preview
                messages = get_messages_by_conversation(session, conv.id, user_id, limit=1)
                last_message = messages[0].content if messages else ""
                
                conversation_list.append({
                    "id": str(conv.id),
                    "user_id": conv.user_id,
                    "last_message_preview": last_message[:50] + "..." if len(last_message) > 50 else last_message,
                    "created_at": conv.created_at.isoformat(),
                    "updated_at": conv.updated_at.isoformat()
                })
            
            return {
                "success": True,
                "data": {
                    "conversations": conversation_list
                },
                "message": "Conversations retrieved successfully"
            }
    
    except Exception as e:
        print(f"Error retrieving user conversations: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/tasks")
async def get_user_tasks(user_id: str, status: str = "all", limit: int = 20):
    """
    Retrieve a list of tasks for a user.
    
    Args:
        user_id: The authenticated user's ID
        status: Filter by task status ("all", "completed", "pending") - defaults to "all"
        limit: Number of tasks to return - defaults to 20
        
    Returns:
        List of user's tasks
    """
    try:
        with get_session() as session:
            tasks = get_tasks_by_user(session, user_id, status, limit)
            
            task_list = []
            for task in tasks:
                task_list.append({
                    "id": str(task.id),
                    "user_id": task.user_id,
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                })
            
            return {
                "success": True,
                "data": {
                    "tasks": task_list
                },
                "message": "Tasks retrieved successfully"
            }
    
    except Exception as e:
        print(f"Error retrieving user tasks: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Include routers from other modules if needed
# app.include_router(auth.router, prefix="/auth", tags=["authentication"])