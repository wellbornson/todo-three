"""
Simple working backend for the AI-Powered Todo Chatbot
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="Simple API for the AI-Powered Todo Chatbot",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Simple response model
class HealthCheck(BaseModel):
    status: str = "healthy"
    message: Optional[str] = "AI-Powered Todo Chatbot API is running!"


@app.get("/", response_model=HealthCheck)
async def root():
    """Root endpoint for health check."""
    return {"status": "healthy", "message": "AI-Powered Todo Chatbot API is running!"}


@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "Service is operational"}


# Placeholder endpoints that would connect to actual functionality
@app.post("/api/{user_id}/chat")
async def chat_endpoint(user_id: str):
    """Placeholder chat endpoint."""
    return {
        "success": True,
        "data": {
            "conversation_id": "placeholder-id",
            "response": "Hello! This is a placeholder response.",
            "timestamp": "2026-01-17T00:00:00Z"
        },
        "message": "Message processed successfully"
    }


@app.get("/api/{user_id}/conversations/{conversation_id}")
async def get_conversation_history(user_id: str, conversation_id: str):
    """Placeholder conversation history endpoint."""
    return {
        "success": True,
        "data": {
            "conversation": {
                "id": conversation_id,
                "user_id": user_id,
                "created_at": "2026-01-17T00:00:00Z",
                "updated_at": "2026-01-17T00:00:00Z"
            },
            "messages": []
        },
        "message": "Conversation history retrieved successfully"
    }


@app.get("/api/{user_id}/conversations")
async def get_user_conversations(user_id: str):
    """Placeholder user conversations endpoint."""
    return {
        "success": True,
        "data": {
            "conversations": []
        },
        "message": "Conversations retrieved successfully"
    }


@app.get("/api/{user_id}/tasks")
async def get_user_tasks(user_id: str):
    """Placeholder user tasks endpoint."""
    return {
        "success": True,
        "data": {
            "tasks": []
        },
        "message": "Tasks retrieved successfully"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)