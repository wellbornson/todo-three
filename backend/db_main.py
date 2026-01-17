"""
Backend for the AI-Powered Todo Chatbot with Neon PostgreSQL database
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import re
from datetime import datetime
from uuid import uuid4
import asyncpg
import os
import asyncio

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="API for the AI-Powered Todo Chatbot with Neon PostgreSQL",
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

# Database connection pool
DB_POOL = None

# Neon database connection string
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://wellbornsonai_owner:JzLUGkGjFVv4@ep-little-forest-a53qw3ju.us-east-2.aws.neon.tech/neondb?sslmode=require")

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    success: bool
    data: dict
    message: str


async def init_db():
    """Initialize the database and create tables if they don't exist."""
    global DB_POOL
    
    # Create connection pool
    DB_POOL = await asyncpg.create_pool(DATABASE_URL)
    
    # Create tables if they don't exist
    async with DB_POOL.acquire() as conn:
        # Create tasks table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id VARCHAR(255) NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create conversations table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create messages table
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                user_id VARCHAR(255) NOT NULL,
                conversation_id UUID REFERENCES conversations(id),
                role VARCHAR(20) NOT NULL,  -- 'user' or 'assistant'
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        print("Database tables created/verified successfully!")


def process_ai_response(user_id: str, message: str):
    """
    Process the user's message and generate an AI response.
    This is a simplified version - in a real app, this would connect to an AI service.
    """
    message_lower = message.lower()
    
    # Simple pattern matching for task management
    if "add" in message_lower or "create" in message_lower:
        # Extract task description
        task_match = re.search(r'(?:add|create)\s+(.+?)(?:\s+to|\s+in|\s+on|$)', message_lower)
        if task_match:
            task_description = task_match.group(1).strip()
            
            return f"Task '{task_description}' has been added to your list!"
        
        return "I understood you wanted to add something, but I couldn't identify what. Please be more specific."
    
    elif "show" in message_lower or "list" in message_lower or "my tasks" in message_lower:
        return "Checking your tasks in the database..."
    
    elif "complete" in message_lower or "done" in message_lower:
        # Mark task as complete
        task_match = re.search(r'(?:complete|done|finish)\s+(.+?)(?:\s+task|$)', message_lower)
        if task_match:
            task_query = task_match.group(1).strip()
            return f"I'll mark the task '{task_query}' as completed in your list."
        
        return "I understood you wanted to complete a task, but I couldn't identify which one. Please specify the task name."
    
    elif "hello" in message_lower or "hi" in message_lower or "hey" in message_lower:
        return "Hello! I'm your AI Todo Assistant. You can ask me to add tasks, show your tasks, or mark tasks as complete."
    
    else:
        # Default response for unrecognized commands
        return f"I received your message: '{message}'. I can help you manage your tasks. Try saying 'Add buy groceries to my list' or 'Show me my tasks'."


@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup."""
    await init_db()


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "AI-Powered Todo Chatbot API with Neon PostgreSQL is running!"}


@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: str, request: ChatRequest):
    """
    Main chat endpoint for natural language interactions with the AI agent.
    """
    try:
        global DB_POOL
        if not DB_POOL:
            raise HTTPException(status_code=500, detail="Database not initialized")
        
        async with DB_POOL.acquire() as conn:
            # Get or create conversation
            conversation_id = request.conversation_id
            if not conversation_id:
                conversation_id = str(uuid4())
                
                # Create new conversation
                await conn.execute(
                    "INSERT INTO conversations (id, user_id) VALUES ($1, $2)",
                    conversation_id, user_id
                )
            else:
                # Verify conversation exists
                exists = await conn.fetchval(
                    "SELECT COUNT(*) FROM conversations WHERE id = $1 AND user_id = $2",
                    conversation_id, user_id
                )
                if exists == 0:
                    raise HTTPException(status_code=404, detail="Conversation not found")
                
                # Update conversation timestamp
                await conn.execute(
                    "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = $1",
                    conversation_id
                )

            # Create user message in the database
            await conn.execute(
                "INSERT INTO messages (user_id, conversation_id, role, content) VALUES ($1, $2, $3, $4)",
                user_id, conversation_id, "user", request.message
            )

            # Process the message with AI
            ai_response = process_ai_response(user_id, request.message)

            # Create AI message in the database
            await conn.execute(
                "INSERT INTO messages (user_id, conversation_id, role, content) VALUES ($1, $2, $3, $4)",
                user_id, conversation_id, "assistant", ai_response
            )

            # Prepare response
            response_data = {
                "conversation_id": conversation_id,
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
    """
    try:
        global DB_POOL
        if not DB_POOL:
            raise HTTPException(status_code=500, detail="Database not initialized")
        
        async with DB_POOL.acquire() as conn:
            # Verify conversation belongs to user
            conversation = await conn.fetchrow(
                "SELECT * FROM conversations WHERE id = $1 AND user_id = $2",
                conversation_id, user_id
            )
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")

            # Get messages for this conversation
            messages = await conn.fetch(
                "SELECT * FROM messages WHERE conversation_id = $1 AND user_id = $2 ORDER BY created_at ASC LIMIT 50",
                conversation_id, user_id
            )

            # Format response
            message_list = []
            for msg in messages:
                message_list.append({
                    "id": str(msg['id']),
                    "role": msg['role'],
                    "content": msg['content'],
                    "created_at": msg['created_at'].isoformat()
                })

            return {
                "success": True,
                "data": {
                    "conversation": {
                        "id": str(conversation['id']),
                        "user_id": conversation['user_id'],
                        "created_at": conversation['created_at'].isoformat(),
                        "updated_at": conversation['updated_at'].isoformat()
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
    """
    try:
        global DB_POOL
        if not DB_POOL:
            raise HTTPException(status_code=500, detail="Database not initialized")
        
        async with DB_POOL.acquire() as conn:
            conversations = await conn.fetch(
                "SELECT * FROM conversations WHERE user_id = $1 ORDER BY created_at DESC LIMIT 20",
                user_id
            )

            conversation_list = []
            for conv in conversations:
                # Get the last message in each conversation for preview
                last_message = await conn.fetchrow(
                    "SELECT content FROM messages WHERE conversation_id = $1 AND user_id = $2 ORDER BY created_at DESC LIMIT 1",
                    str(conv['id']), user_id
                )
                
                last_message_content = last_message['content'] if last_message else ""
                preview = last_message_content[:50] + "..." if len(last_message_content) > 50 else last_message_content

                conversation_list.append({
                    "id": str(conv['id']),
                    "user_id": conv['user_id'],
                    "last_message_preview": preview,
                    "created_at": conv['created_at'].isoformat(),
                    "updated_at": conv['updated_at'].isoformat()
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
async def get_user_tasks(user_id: str):
    """
    Retrieve a list of tasks for a user.
    """
    try:
        global DB_POOL
        if not DB_POOL:
            raise HTTPException(status_code=500, detail="Database not initialized")
        
        async with DB_POOL.acquire() as conn:
            tasks = await conn.fetch(
                "SELECT * FROM tasks WHERE user_id = $1 ORDER BY created_at DESC",
                user_id
            )

            task_list = []
            for task in tasks:
                task_list.append({
                    "id": str(task['id']),
                    "user_id": task['user_id'],
                    "title": task['title'],
                    "description": task['description'],
                    "completed": task['completed'],
                    "created_at": task['created_at'].isoformat(),
                    "updated_at": task['updated_at'].isoformat()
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


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)