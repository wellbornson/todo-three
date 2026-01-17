"""
AI-Powered Todo Chatbot with Robust Environment Loading and OpenAI Integration
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import re
from datetime import datetime
from uuid import uuid4
import asyncpg
import os
from dotenv import load_dotenv
import openai
from openai import OpenAI
import traceback
import json

# Robust environment loading
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(dotenv_path=env_path, override=True)

# Get and validate OpenAI API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Key validation
if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here" or "your_openai_api_key_here" in OPENAI_API_KEY:
    print("FATAL ERROR: OpenAI Key not found in .env")
    print(f"Current key value: {OPENAI_API_KEY}")
    exit(1)

# Print first part of key for verification (without exposing full key)
print(f"OpenAI API key loaded: {OPENAI_API_KEY[:10]}...")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="API for the AI-Powered Todo Chatbot with Robust Environment Loading",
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

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("ERROR: DATABASE_URL not found in environment variables!")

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
    
    if not DATABASE_URL:
        print("ERROR: Cannot initialize database - DATABASE_URL not set")
        return
    
    try:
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
    except Exception as e:
        print(f"ERROR initializing database: {str(e)}")
        traceback.print_exc()


# MCP Tools for task management
class TaskManager:
    @staticmethod
    async def add_task(user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """Add a new task to the database."""
        global DB_POOL
        if not DB_POOL:
            print("ERROR: Database not initialized in add_task")
            return {"error": "Database not initialized"}
        
        try:
            async with DB_POOL.acquire() as conn:
                task_id = str(uuid4())
                await conn.execute(
                    "INSERT INTO tasks (id, user_id, title, description) VALUES ($1, $2, $3, $4)",
                    task_id, user_id, title, description or f"Task: {title}"
                )
            
            print(f"Task added: {title} for user {user_id}")
            return {
                "success": True,
                "task_id": task_id,
                "message": f"Task '{title}' has been added to your list!"
            }
        except Exception as e:
            print(f"ERROR adding task: {str(e)}")
            traceback.print_exc()
            return {"error": f"Failed to add task: {str(e)}"}
    
    @staticmethod
    async def list_tasks(user_id: str) -> Dict[str, Any]:
        """List all tasks for a user."""
        global DB_POOL
        if not DB_POOL:
            print("ERROR: Database not initialized in list_tasks")
            return {"error": "Database not initialized"}
        
        try:
            async with DB_POOL.acquire() as conn:
                records = await conn.fetch(
                    "SELECT * FROM tasks WHERE user_id = $1 ORDER BY created_at DESC",
                    user_id
                )
            
            tasks = []
            for record in records:
                tasks.append({
                    "id": str(record['id']),
                    "title": record['title'],
                    "completed": record['completed'],
                    "created_at": record['created_at'].isoformat()
                })
            
            print(f"Retrieved {len(tasks)} tasks for user {user_id}")
            return {
                "success": True,
                "tasks": tasks,
                "message": f"You have {len(tasks)} tasks in your list."
            }
        except Exception as e:
            print(f"ERROR listing tasks: {str(e)}")
            traceback.print_exc()
            return {"error": f"Failed to list tasks: {str(e)}"}
    
    @staticmethod
    async def complete_task(user_id: str, task_query: str) -> Dict[str, Any]:
        """Mark a task as completed."""
        global DB_POOL
        if not DB_POOL:
            print("ERROR: Database not initialized in complete_task")
            return {"error": "Database not initialized"}
        
        try:
            async with DB_POOL.acquire() as conn:
                # Find the task
                record = await conn.fetchrow(
                    "SELECT * FROM tasks WHERE user_id = $1 AND title ILIKE $2 AND completed = FALSE LIMIT 1",
                    user_id, f'%{task_query}%'
                )
                
                if record:
                    await conn.execute(
                        "UPDATE tasks SET completed = TRUE, updated_at = CURRENT_TIMESTAMP WHERE id = $1",
                        str(record['id'])
                    )
                    print(f"Task completed: {record['title']} for user {user_id}")
                    return {
                        "success": True,
                        "message": f"Task '{record['title']}' has been marked as completed!"
                    }
                else:
                    print(f"Task not found: {task_query} for user {user_id}")
                    return {
                        "success": False,
                        "message": f"Could not find task matching '{task_query}'"
                    }
        except Exception as e:
            print(f"ERROR completing task: {str(e)}")
            traceback.print_exc()
            return {"error": f"Failed to complete task: {str(e)}"}


def process_with_openai_agent(user_id: str, user_message: str, conversation_history: List[Dict[str, str]] = []) -> str:
    """
    Process the user's message with the OpenAI agent.
    """
    print(f"Processing with OpenAI agent - User: {user_message}")
    
    try:
        # Prepare the conversation for the AI
        messages = [
            {"role": "system", "content": "You are a helpful Todo assistant. Use tools to manage tasks based on user intent. Confirm actions. User_id is always required."},
        ]
        
        # Add conversation history
        for msg in conversation_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Add the current user message
        messages.append({"role": "user", "content": user_message})
        
        print(f"Sending {len(messages)} messages to OpenAI")
        
        # Define available functions/tools
        functions = [
            {
                "name": "add_task",
                "description": "Add a new task to the user's list",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "The user's ID"},
                        "title": {"type": "string", "description": "The task title"},
                        "description": {"type": "string", "description": "Optional description of the task"}
                    },
                    "required": ["user_id", "title"]
                }
            },
            {
                "name": "list_tasks",
                "description": "List all tasks for the user",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "The user's ID"}
                    },
                    "required": ["user_id"]
                }
            },
            {
                "name": "complete_task",
                "description": "Mark a task as completed",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "The user's ID"},
                        "task_query": {"type": "string", "description": "The task to mark as completed"}
                    },
                    "required": ["user_id", "task_query"]
                }
            }
        ]
        
        print("Calling OpenAI API with gpt-4o-mini...")
        
        # Call OpenAI API with error handling
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",  # Using gpt-4o-mini as requested
                messages=messages,
                functions=functions,
                function_call="auto",  # Auto-determine when to call functions
                temperature=0.7
            )
            
            print(f"OpenAI API response received: {response}")
            
        except openai.AuthenticationError as e:
            print(f"OpenAI Authentication Error: {str(e)}")
            print("This error typically means the API key is invalid or expired.")
            return f"Sorry, there's an issue with the OpenAI API key: {str(e)}"
        except openai.RateLimitError as e:
            print(f"OpenAI Rate Limit Error: {str(e)}")
            return f"Sorry, we've hit the OpenAI rate limit. Please try again later."
        except openai.APIError as e:
            print(f"OpenAI API Error: {str(e)}")
            print(f"Error Type: {e.type}")
            print(f"Error Code: {e.code}")
            print(f"Error Param: {e.param}")
            print(f"Error Message: {e.message}")
            traceback.print_exc()
            return f"Sorry, I encountered an API error: {str(e)}"
        except Exception as e:
            print(f"General Error calling OpenAI API: {str(e)}")
            traceback.print_exc()
            return f"Sorry, I encountered an error: {str(e)}"
        
        # Check if the response contains a function call
        if response.choices[0].finish_reason == "function_call":
            print("Function call detected in response")
            # Extract function name and arguments
            function_call = response.choices[0].message.function_call
            function_name = function_call.name
            # Safely parse arguments
            try:
                function_args = json.loads(function_call.arguments)
            except json.JSONDecodeError:
                print(f"Error parsing function arguments: {function_call.arguments}")
                return "Sorry, I had trouble processing your request."
            
            print(f"Function called: {function_name} with args: {function_args}")
            
            # Execute the appropriate function
            import asyncio
            if function_name == "add_task":
                result = asyncio.run(TaskManager.add_task(**function_args))
            elif function_name == "list_tasks":
                result = asyncio.run(TaskManager.list_tasks(**function_args))
            elif function_name == "complete_task":
                result = asyncio.run(TaskManager.complete_task(**function_args))
            else:
                print(f"Unknown function: {function_name}")
                return f"Unknown function: {function_name}"
            
            # Return the result of the function call
            return result.get("message", "Operation completed.")
        else:
            print("No function call, returning AI message")
            # If no function call was made, return the AI's response
            ai_message = response.choices[0].message.content
            if ai_message:
                print(f"AI Response: {ai_message}")
                return ai_message
            else:
                print("No content in AI response")
                return "I processed your request but didn't generate a specific response."
    
    except Exception as e:
        print(f"Error processing with OpenAI agent: {str(e)}")
        traceback.print_exc()
        return f"Sorry, I encountered an error processing your request: {str(e)}"


@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup."""
    print("Starting up application...")
    
    if DATABASE_URL:
        print(f"Database URL found: {DATABASE_URL[:50]}...")
        await init_db()
    else:
        print("ERROR: DATABASE_URL not found in environment variables!")
    
    # Test OpenAI connection
    if OPENAI_API_KEY:
        print("Testing OpenAI connection...")
        try:
            test_response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": "Test connection"}],
                max_tokens=5
            )
            print(f"OpenAI connection successful! Test response: {test_response.choices[0].message.content}")
        except Exception as e:
            print(f"OpenAI connection failed: {str(e)}")
            traceback.print_exc()
    else:
        print("ERROR: OPENAI_API_KEY not found in environment variables!")


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "AI-Powered Todo Chatbot API with Robust Environment Loading is running!"}


@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: str, request: ChatRequest):
    """
    Main chat endpoint for natural language interactions with the AI agent.
    """
    print(f"\n=== NEW CHAT REQUEST ===")
    print(f"User ID: {user_id}")
    print(f"Message: {request.message}")
    print(f"Conversation ID: {request.conversation_id}")
    
    try:
        global DB_POOL
        if not DB_POOL:
            print("ERROR: Database not initialized")
            raise HTTPException(status_code=500, detail="Database not initialized")
        
        async with DB_POOL.acquire() as conn:
            # Get or create conversation
            conversation_id = request.conversation_id
            if not conversation_id:
                conversation_id = str(uuid4())
                print(f"Creating new conversation: {conversation_id}")
                
                # Create new conversation
                await conn.execute(
                    "INSERT INTO conversations (id, user_id) VALUES ($1, $2)",
                    conversation_id, user_id
                )
            else:
                print(f"Using existing conversation: {conversation_id}")
                # Verify conversation exists
                exists = await conn.fetchval(
                    "SELECT COUNT(*) FROM conversations WHERE id = $1 AND user_id = $2",
                    conversation_id, user_id
                )
                if exists == 0:
                    print(f"ERROR: Conversation not found: {conversation_id}")
                    raise HTTPException(status_code=404, detail="Conversation not found")
                
                # Update conversation timestamp
                await conn.execute(
                    "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = $1",
                    conversation_id
                )

            # Create user message in the database
            print("Storing user message in database...")
            await conn.execute(
                "INSERT INTO messages (user_id, conversation_id, role, content) VALUES ($1, $2, $3, $4)",
                user_id, conversation_id, "user", request.message
            )

            # Get conversation history for context
            print("Fetching conversation history...")
            history_records = await conn.fetch(
                "SELECT role, content FROM messages WHERE conversation_id = $1 AND user_id = $2 ORDER BY created_at ASC",
                conversation_id, user_id
            )
            
            conversation_history = []
            for record in history_records:
                conversation_history.append({
                    "role": record['role'],
                    "content": record['content']
                })
            
            print(f"Loaded {len(conversation_history)} messages from history")

            # Process the message with the OpenAI agent
            print("Processing message with OpenAI agent...")
            ai_response = process_with_openai_agent(user_id, request.message, conversation_history)
            print(f"AI Response: {ai_response}")

            # Create AI message in the database
            print("Storing AI response in database...")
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
            
            print(f"Returning response: {response_data}")
            print("=== END CHAT REQUEST ===\n")

            return ChatResponse(
                success=True,
                data=response_data,
                message="Message processed successfully"
            )

    except HTTPException as he:
        print(f"HTTP Exception: {he.detail}")
        raise
    except Exception as e:
        print(f"ERROR in chat endpoint: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/api/{user_id}/conversations/{conversation_id}")
async def get_conversation_history(user_id: str, conversation_id: str):
    """
    Retrieve conversation history for a specific conversation.
    """
    print(f"Getting conversation history - User: {user_id}, Conv: {conversation_id}")
    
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
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/conversations")
async def get_user_conversations(user_id: str):
    """
    Retrieve a list of all conversations for a user.
    """
    print(f"Getting conversations for user: {user_id}")
    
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
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/tasks")
async def get_user_tasks(user_id: str):
    """
    Retrieve a list of tasks for a user.
    """
    print(f"Getting tasks for user: {user_id}")
    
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
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)