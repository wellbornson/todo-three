"""
AI-Powered Todo Chatbot with Pydantic v2 and SQLModel Compatibility for Python 3.14
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import re
from datetime import datetime
from uuid import uuid4
import os
from dotenv import load_dotenv
from sqlmodel import SQLModel, Field, create_engine, Session, select
from contextlib import contextmanager
import openai
from openai import OpenAI
import traceback
import json
from pydantic import ConfigDict


# Reload environment variables
load_dotenv(override=True)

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

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL")

# Validate database URL
if not DATABASE_URL or not DATABASE_URL.startswith("postgresql://"):
    print(f"FATAL ERROR: Invalid DATABASE_URL in .env")
    print(f"Current URL: {DATABASE_URL}")
    exit(1)

print(f"Database URL loaded: {DATABASE_URL[:50]}...")

# Define models with Pydantic v2 compatibility
class TaskBase(SQLModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    user_id: str = Field(description="ID of the user who owns this task")
    title: str = Field(min_length=1, max_length=255, description="Title of the task")
    description: Optional[str] = Field(default=None, max_length=1000, description="Detailed description of the task")
    completed: bool = Field(default=False, description="Whether the task is completed")


class Task(TaskBase, table=True):
    """Task model representing a todo item."""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when task was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when task was last updated")


class ConversationBase(SQLModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    """Base model for Conversation with common fields."""
    user_id: str = Field(description="ID of the user who owns this conversation")


class Conversation(ConversationBase, table=True):
    """Conversation model representing a conversation thread."""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when conversation was created")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when conversation was last updated")


class MessageBase(SQLModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    """Base model for Message with common fields."""
    user_id: str = Field(description="ID of the user who owns this message")
    conversation_id: str = Field(description="ID of the conversation this message belongs to")
    role: str = Field(description="Role of the message sender")
    content: str = Field(min_length=1, max_length=10000, description="Content of the message")


class Message(MessageBase, table=True):
    """Message model representing individual messages in a conversation."""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    id: Optional[str] = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when message was created")


# Initialize database engine
engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables():
    """Create database tables."""
    SQLModel.metadata.create_all(bind=engine)
    print("Database tables created/verified successfully!")


# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="API for the AI-Powered Todo Chatbot with Pydantic v2 and SQLModel Compatibility",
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


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    success: bool
    data: dict
    message: str


# MCP Tools for task management
class TaskManager:
    @staticmethod
    def add_task(user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """Add a new task to the database."""
        try:
            with Session(engine) as session:
                task = Task(
                    user_id=user_id,
                    title=title,
                    description=description or f"Task: {title}",
                    completed=False
                )
                session.add(task)
                session.commit()
                session.refresh(task)
            
            print(f"Task added: {title} for user {user_id}")
            return {
                "success": True,
                "task_id": task.id,
                "message": f"Task '{title}' has been added to your list!"
            }
        except Exception as e:
            print(f"ERROR adding task: {str(e)}")
            traceback.print_exc()
            return {"error": f"Failed to add task: {str(e)}"}
    
    @staticmethod
    def list_tasks(user_id: str) -> Dict[str, Any]:
        """List all tasks for a user."""
        try:
            with Session(engine) as session:
                statement = select(Task).where(Task.user_id == user_id)
                tasks = session.exec(statement).all()
            
            task_list = []
            for task in tasks:
                task_list.append({
                    "id": task.id,
                    "title": task.title,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat()
                })
            
            print(f"Retrieved {len(task_list)} tasks for user {user_id}")
            return {
                "success": True,
                "tasks": task_list,
                "message": f"You have {len(task_list)} tasks in your list."
            }
        except Exception as e:
            print(f"ERROR listing tasks: {str(e)}")
            traceback.print_exc()
            return {"error": f"Failed to list tasks: {str(e)}"}
    
    @staticmethod
    def complete_task(user_id: str, task_query: str) -> Dict[str, Any]:
        """Mark a task as completed."""
        try:
            with Session(engine) as session:
                # Find the task
                statement = select(Task).where(
                    Task.user_id == user_id,
                    Task.title.contains(task_query),
                    Task.completed == False
                )
                task = session.exec(statement).first()
                
                if task:
                    task.completed = True
                    task.updated_at = datetime.utcnow()
                    session.add(task)
                    session.commit()
                    session.refresh(task)
                    print(f"Task completed: {task.title} for user {user_id}")
                    return {
                        "success": True,
                        "message": f"Task '{task.title}' has been marked as completed!"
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
            if function_name == "add_task":
                result = TaskManager.add_task(**function_args)
            elif function_name == "list_tasks":
                result = TaskManager.list_tasks(**function_args)
            elif function_name == "complete_task":
                result = TaskManager.complete_task(**function_args)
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
    """Initialize database tables on startup."""
    print("Starting up application...")
    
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
    
    # Create database tables
    create_db_and_tables()
    print("Database connected and tables verified!")


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "AI-Powered Todo Chatbot API with Pydantic v2 and SQLModel Compatibility is running!"}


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
        with Session(engine) as session:
            # Get or create conversation
            conversation_id = request.conversation_id
            if not conversation_id:
                conversation_id = str(uuid4())
                print(f"Creating new conversation: {conversation_id}")
                
                # Create new conversation
                conversation = Conversation(
                    id=conversation_id,
                    user_id=user_id
                )
                session.add(conversation)
                session.commit()
                session.refresh(conversation)
            else:
                print(f"Using existing conversation: {conversation_id}")
                # Verify conversation exists
                statement = select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id
                )
                conversation = session.exec(statement).first()
                
                if not conversation:
                    print(f"ERROR: Conversation not found: {conversation_id}")
                    raise HTTPException(status_code=404, detail="Conversation not found")
                
                # Update conversation timestamp
                conversation.updated_at = datetime.utcnow()
                session.add(conversation)
                session.commit()

            # Create user message in the database
            print("Storing user message in database...")
            user_message = Message(
                user_id=user_id,
                conversation_id=conversation_id,
                role="user",
                content=request.message
            )
            session.add(user_message)
            session.commit()
            session.refresh(user_message)

            # Get conversation history for context
            print("Fetching conversation history...")
            statement = select(Message).where(
                Message.conversation_id == conversation_id,
                Message.user_id == user_id
            ).order_by(Message.created_at.asc())
            history_records = session.exec(statement).all()
            
            conversation_history = []
            for record in history_records:
                conversation_history.append({
                    "role": record.role,
                    "content": record.content
                })
            
            print(f"Loaded {len(conversation_history)} messages from history")

            # Process the message with the OpenAI agent
            print("Processing message with OpenAI agent...")
            ai_response = process_with_openai_agent(user_id, request.message, conversation_history)
            print(f"AI Response: {ai_response}")

            # Create AI message in the database
            print("Storing AI response in database...")
            ai_message = Message(
                user_id=user_id,
                conversation_id=conversation_id,
                role="assistant",
                content=ai_response
            )
            session.add(ai_message)
            session.commit()
            session.refresh(ai_message)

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
        with Session(engine) as session:
            # Verify conversation belongs to user
            statement = select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            conversation = session.exec(statement).first()
            
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")

            # Get messages for this conversation
            statement = select(Message).where(
                Message.conversation_id == conversation_id,
                Message.user_id == user_id
            ).order_by(Message.created_at.asc()).limit(50)
            messages = session.exec(statement).all()

            # Format response
            message_list = []
            for msg in messages:
                message_list.append({
                    "id": msg.id,
                    "role": msg.role,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat()
                })

            return {
                "success": True,
                "data": {
                    "conversation": {
                        "id": conversation.id,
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
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/conversations")
async def get_user_conversations(user_id: str):
    """
    Retrieve a list of all conversations for a user.
    """
    print(f"Getting conversations for user: {user_id}")
    
    try:
        with Session(engine) as session:
            statement = select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.created_at.desc()).limit(20)
            conversations = session.exec(statement).all()

            conversation_list = []
            for conv in conversations:
                # Get the last message in each conversation for preview
                message_statement = select(Message).where(
                    Message.conversation_id == conv.id,
                    Message.user_id == user_id
                ).order_by(Message.created_at.desc()).limit(1)
                last_message = session.exec(message_statement).first()
                
                last_message_content = last_message.content if last_message else ""
                preview = last_message_content[:50] + "..." if len(last_message_content) > 50 else last_message_content

                conversation_list.append({
                    "id": conv.id,
                    "user_id": conv.user_id,
                    "last_message_preview": preview,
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
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/tasks")
async def get_user_tasks(user_id: str):
    """
    Retrieve a list of tasks for a user.
    """
    print(f"Getting tasks for user: {user_id}")
    
    try:
        with Session(engine) as session:
            statement = select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())
            tasks = session.exec(statement).all()

            task_list = []
            for task in tasks:
                task_list.append({
                    "id": task.id,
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
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)