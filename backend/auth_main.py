"""
AI-Powered Todo Chatbot with Enhanced Error Handling and Authentication
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import re
from datetime import datetime
from uuid import uuid4
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import openai
from openai import OpenAI
import traceback
import json
import logging
import hashlib

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Reload environment variables
load_dotenv(override=True)

# Get and validate OpenAI API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Key validation
if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here" or "your_openai_api_key_here" in OPENAI_API_KEY:
    logger.error("FATAL ERROR: OpenAI Key not found in .env")
    logger.error(f"Current key value: {OPENAI_API_KEY}")
    exit(1)

# Print first part of key for verification (without exposing full key)
logger.info(f"OpenAI API key loaded: {OPENAI_API_KEY[:10]}...")

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL")

# Validate database URL
if not DATABASE_URL or not DATABASE_URL.startswith("postgresql://"):
    logger.error(f"FATAL ERROR: Invalid DATABASE_URL in .env")
    logger.error(f"Current URL: {DATABASE_URL}")
    exit(1)

logger.info(f"Database URL loaded: {DATABASE_URL[:50]}...")

# SQLAlchemy setup
Base = declarative_base()

# Define SQLAlchemy models
class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)  # Using UUID as string
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False)  # Foreign key to User
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(String, primary_key=True, index=True)  # Changed to String for UUID
    user_id = Column(String, nullable=False)  # Foreign key to User
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False)  # Foreign key to User
    conversation_id = Column(String, nullable=False)  # Changed to String for UUID
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# Initialize database engine
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created/verified successfully!")


# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="API for the AI-Powered Todo Chatbot with Authentication",
    version="1.0.0",
)

# Add CORS middleware with wildcard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins to prevent blocking
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    success: bool
    data: dict
    message: str


class SignupRequest(BaseModel):
    email: str
    password: str


class SigninRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    success: bool
    user_id: str
    message: str


# Helper function to hash passwords
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# Authentication endpoints
@app.post("/auth/signup", response_model=AuthResponse)
async def signup(request: SignupRequest):
    """Create a new user account."""
    try:
        db = SessionLocal()
        
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == request.email).first()
        if existing_user:
            db.close()
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create new user
        user_id = str(uuid4())
        user = User(
            id=user_id,
            email=request.email,
            password_hash=hash_password(request.password),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        db.close()
        
        logger.info(f"New user created: {request.email}")
        return AuthResponse(
            success=True,
            user_id=user.id,
            message="Account created successfully"
        )
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Signup failed: {str(e)}")


@app.post("/auth/signin", response_model=AuthResponse)
async def signin(request: SigninRequest):
    """Authenticate user and return user ID."""
    try:
        db = SessionLocal()
        
        # Find user by email
        user = db.query(User).filter(User.email == request.email).first()
        db.close()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Verify password
        if user.password_hash != hash_password(request.password):
            raise HTTPException(status_code=401, detail="Invalid password")
        
        logger.info(f"User signed in: {request.email}")
        return AuthResponse(
            success=True,
            user_id=user.id,
            message="Sign in successful"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signin error: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Signin failed: {str(e)}")


# MCP Tools for task management
class TaskManager:
    @staticmethod
    def add_task(user_id: str, title: str, description: str | None = None) -> Dict[str, Any]:
        """Add a new task to the database."""
        try:
            logger.debug(f"Adding task: {title} for user: {user_id}")
            db = SessionLocal()
            task = Task(
                user_id=user_id,
                title=title,
                description=description or f"Task: {title}",
                completed=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(task)
            db.commit()
            db.refresh(task)
            db.close()
            
            logger.info(f"Task added: {title} for user {user_id}")
            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{title}' has been added to your list!"
            }
        except Exception as e:
            logger.error(f"ERROR adding task: {str(e)}")
            logger.error(traceback.format_exc())
            return {"error": f"Failed to add task: {str(e)}"}
    
    @staticmethod
    def list_tasks(user_id: str) -> Dict[str, Any]:
        """List all tasks for a user."""
        try:
            logger.debug(f"Listing tasks for user: {user_id}")
            db = SessionLocal()
            tasks = db.query(Task).filter(Task.user_id == user_id).all()
            db.close()
            
            task_list = []
            for task in tasks:
                task_list.append({
                    "id": str(task.id),
                    "title": task.title,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat() if task.created_at else None
                })
            
            logger.info(f"Retrieved {len(task_list)} tasks for user {user_id}")
            return {
                "success": True,
                "tasks": task_list,
                "message": f"You have {len(task_list)} tasks in your list."
            }
        except Exception as e:
            logger.error(f"ERROR listing tasks: {str(e)}")
            logger.error(traceback.format_exc())
            return {"error": f"Failed to list tasks: {str(e)}"}
    
    @staticmethod
    def complete_task(user_id: str, task_query: str) -> Dict[str, Any]:
        """Mark a task as completed."""
        try:
            logger.debug(f"Completing task: {task_query} for user: {user_id}")
            db = SessionLocal()
            # Find the task
            task = db.query(Task).filter(
                Task.user_id == user_id,
                Task.title.contains(task_query),
                Task.completed == False
            ).first()
            
            if task:
                task.completed = True
                task.updated_at = datetime.utcnow()
                db.add(task)
                db.commit()
                db.refresh(task)
                db.close()
                logger.info(f"Task completed: {task.title} for user {user_id}")
                return {
                    "success": True,
                    "message": f"Task '{task.title}' has been marked as completed!"
                }
            else:
                db.close()
                logger.warning(f"Task not found: {task_query} for user {user_id}")
                return {
                    "success": False,
                    "message": f"Could not find task matching '{task_query}'"
                }
        except Exception as e:
            logger.error(f"ERROR completing task: {str(e)}")
            logger.error(traceback.format_exc())
            return {"error": f"Failed to complete task: {str(e)}"}


def process_with_openai_agent(user_id: str, user_message: str, conversation_history: List[Dict[str, str]] = []) -> str:
    """
    Process the user's message with the OpenAI agent.
    """
    logger.debug(f"Processing with OpenAI agent - User: {user_message}")
    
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
        
        logger.debug(f"Sending {len(messages)} messages to OpenAI")
        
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
        
        logger.debug("Calling OpenAI API with gpt-4o-mini...")
        
        # Call OpenAI API with error handling
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",  # Using gpt-4o-mini as requested
                messages=messages,
                functions=functions,
                function_call="auto",  # Auto-determine when to call functions
                temperature=0.7
            )
            
            logger.debug(f"OpenAI API response received: {response}")
            
        except openai.AuthenticationError as e:
            logger.error(f"OpenAI Authentication Error: {str(e)}")
            logger.error("This error typically means the API key is invalid or expired.")
            return f"Sorry, there's an issue with the OpenAI API key: {str(e)}"
        except openai.RateLimitError as e:
            logger.error(f"OpenAI Rate Limit Error: {str(e)}")
            return f"Sorry, we've hit the OpenAI rate limit. Please try again later."
        except openai.APIError as e:
            logger.error(f"OpenAI API Error: {str(e)}")
            logger.error(f"Error Type: {e.type}")
            logger.error(f"Error Code: {e.code}")
            logger.error(f"Error Param: {e.param}")
            logger.error(f"Error Message: {e.message}")
            logger.error(traceback.format_exc())
            return f"Sorry, I encountered an API error: {str(e)}"
        except Exception as e:
            logger.error(f"General Error calling OpenAI API: {str(e)}")
            logger.error(traceback.format_exc())
            return f"Sorry, I encountered an error: {str(e)}"
        
        # Check if the response contains a function call
        if response.choices[0].finish_reason == "function_call":
            logger.debug("Function call detected in response")
            # Extract function name and arguments
            function_call = response.choices[0].message.function_call
            function_name = function_call.name
            # Safely parse arguments
            try:
                function_args = json.loads(function_call.arguments)
            except json.JSONDecodeError:
                logger.error(f"Error parsing function arguments: {function_call.arguments}")
                return "Sorry, I had trouble processing your request."
            
            logger.debug(f"Function called: {function_name} with args: {function_args}")
            
            # Execute the appropriate function
            if function_name == "add_task":
                result = TaskManager.add_task(**function_args)
            elif function_name == "list_tasks":
                result = TaskManager.list_tasks(**function_args)
            elif function_name == "complete_task":
                result = TaskManager.complete_task(**function_args)
            else:
                logger.error(f"Unknown function: {function_name}")
                return f"Unknown function: {function_name}"
            
            # Return the result of the function call
            return result.get("message", "Operation completed.")
        else:
            logger.debug("No function call, returning AI message")
            # If no function call was made, return the AI's response
            ai_message = response.choices[0].message.content
            if ai_message:
                logger.debug(f"AI Response: {ai_message}")
                return ai_message
            else:
                logger.warning("No content in AI response")
                return "I processed your request but didn't generate a specific response."
    
    except Exception as e:
        logger.error(f"Error processing with OpenAI agent: {str(e)}")
        logger.error(traceback.format_exc())
        return f"Sorry, I encountered an error processing your request: {str(e)}"


@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup."""
    logger.info("Starting up application...")
    
    # Test OpenAI connection
    if OPENAI_API_KEY:
        logger.info("Testing OpenAI connection...")
        try:
            test_response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": "Test connection"}],
                max_tokens=5
            )
            logger.info(f"OpenAI connection successful! Test response: {test_response.choices[0].message.content}")
        except Exception as e:
            logger.error(f"OpenAI connection failed: {str(e)}")
            logger.error(traceback.format_exc())
    else:
        logger.error("ERROR: OPENAI_API_KEY not found in environment variables!")
    
    logger.info("Database connected and tables verified!")


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "AI-Powered Todo Chatbot API with Authentication is running!"}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler to log all unhandled exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    logger.error(traceback.format_exc())
    return {"detail": "Internal server error", "status_code": 500}


@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: str, request: ChatRequest):
    """
    Main chat endpoint for natural language interactions with the AI agent.
    """
    logger.info(f"\n=== NEW CHAT REQUEST ===")
    logger.info(f"User ID: {user_id}")
    logger.info(f"Message: {request.message}")
    logger.info(f"Conversation ID: {request.conversation_id}")
    
    # Validate user exists
    db = SessionLocal()
    user_exists = db.query(User).filter(User.id == user_id).first()
    if not user_exists:
        db.close()
        raise HTTPException(status_code=404, detail="User not found. Please sign up or sign in first.")
    db.close()
    
    try:
        logger.debug("Creating database session...")
        db = SessionLocal()
        
        # Get or create conversation
        logger.debug("Fetching or creating conversation...")
        conversation_id = request.conversation_id
        if not conversation_id:
            conversation_id = str(uuid4())
            logger.info(f"Creating new conversation: {conversation_id}")
            
            # Create new conversation
            conversation = Conversation(
                id=conversation_id,
                user_id=user_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
        else:
            logger.info(f"Using existing conversation: {conversation_id}")
            
            # Verify conversation exists
            conversation = db.query(Conversation).filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            ).first()
            
            if not conversation:
                logger.error(f"ERROR: Conversation not found: {conversation_id}")
                db.close()
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            # Update conversation timestamp
            conversation.updated_at = datetime.utcnow()
            db.add(conversation)
            db.commit()

        # Create user message in the database
        logger.debug("Storing user message in database...")
        user_message = Message(
            user_id=user_id,
            conversation_id=conversation_id,
            role="user",
            content=request.message,
            created_at=datetime.utcnow()
        )
        db.add(user_message)
        db.commit()
        db.refresh(user_message)

        # Get conversation history for context
        logger.debug("Fetching conversation history...")
        history_records = db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.user_id == user_id
        ).order_by(Message.created_at.asc()).all()
        
        conversation_history = []
        for record in history_records:
            conversation_history.append({
                "role": record.role,
                "content": record.content
            })
        
        logger.info(f"Loaded {len(conversation_history)} messages from history")

        # Process the message with the OpenAI agent
        logger.debug("Processing message with OpenAI agent...")
        ai_response = process_with_openai_agent(user_id, request.message, conversation_history)
        logger.info(f"AI Response: {ai_response}")

        # Create AI message in the database
        logger.debug("Storing AI response in database...")
        ai_message = Message(
            user_id=user_id,
            conversation_id=conversation_id,
            role="assistant",
            content=ai_response,
            created_at=datetime.utcnow()
        )
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        # Prepare response
        response_data = {
            "conversation_id": conversation_id,
            "response": ai_response,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        db.close()
        logger.info(f"Returning response: {response_data}")
        logger.info("=== END CHAT REQUEST ===\n")

        return ChatResponse(
            success=True,
            data=response_data,
            message="Message processed successfully"
        )

    except HTTPException as he:
        logger.error(f"HTTP Exception: {he.detail}")
        raise
    except Exception as e:
        logger.error(f"Error details: {e}")
        logger.error(f"ERROR in chat endpoint: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/api/{user_id}/conversations/{conversation_id}")
async def get_conversation_history(user_id: str, conversation_id: str):
    """
    Retrieve conversation history for a specific conversation.
    """
    logger.info(f"Getting conversation history - User: {user_id}, Conv: {conversation_id}")
    
    try:
        # Validate user exists
        db = SessionLocal()
        user_exists = db.query(User).filter(User.id == user_id).first()
        if not user_exists:
            db.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        # Verify conversation belongs to user
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        ).first()
        
        if not conversation:
            db.close()
            raise HTTPException(status_code=404, detail="Conversation not found")

        # Get messages for this conversation
        messages = db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.user_id == user_id
        ).order_by(Message.created_at.asc()).limit(50).all()

        # Format response
        message_list = []
        for msg in messages:
            message_list.append({
                "id": str(msg.id),
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at.isoformat() if msg.created_at else None
            })

        db.close()
        
        return {
            "success": True,
            "data": {
                "conversation": {
                    "id": conversation.id,
                    "user_id": conversation.user_id,
                    "created_at": conversation.created_at.isoformat() if conversation.created_at else None,
                    "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None
                },
                "messages": message_list
            },
            "message": "Conversation history retrieved successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error details: {e}")
        logger.error(f"Error retrieving conversation history: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/conversations")
async def get_user_conversations(user_id: str):
    """
    Retrieve a list of all conversations for a user.
    """
    logger.info(f"Getting conversations for user: {user_id}")
    
    try:
        # Validate user exists
        db = SessionLocal()
        user_exists = db.query(User).filter(User.id == user_id).first()
        if not user_exists:
            db.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        conversations = db.query(Conversation).filter(Conversation.user_id == user_id).order_by(Conversation.created_at.desc()).limit(20).all()

        conversation_list = []
        for conv in conversations:
            # Get the last message in each conversation for preview
            last_message = db.query(Message).filter(
                Message.conversation_id == conv.id,
                Message.user_id == user_id
            ).order_by(Message.created_at.desc()).first()
            
            last_message_content = last_message.content if last_message else ""
            preview = last_message_content[:50] + "..." if len(last_message_content) > 50 else last_message_content

            conversation_list.append({
                "id": conv.id,
                "user_id": conv.user_id,
                "last_message_preview": preview,
                "created_at": conv.created_at.isoformat() if conv.created_at else None,
                "updated_at": conv.updated_at.isoformat() if conv.updated_at else None
            })

        db.close()
        
        return {
            "success": True,
            "data": {
                "conversations": conversation_list
            },
            "message": "Conversations retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error details: {e}")
        logger.error(f"Error retrieving user conversations: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/{user_id}/tasks")
async def get_user_tasks(user_id: str):
    """
    Retrieve a list of tasks for a user.
    """
    logger.info(f"Getting tasks for user: {user_id}")
    
    try:
        # Validate user exists
        db = SessionLocal()
        user_exists = db.query(User).filter(User.id == user_id).first()
        if not user_exists:
            db.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        tasks = db.query(Task).filter(Task.user_id == user_id).order_by(Task.created_at.desc()).all()

        task_list = []
        for task in tasks:
            task_list.append({
                "id": str(task.id),
                "user_id": task.user_id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat() if task.created_at else None,
                "updated_at": task.updated_at.isoformat() if task.updated_at else None
            })

        db.close()
        
        return {
            "success": True,
            "data": {
                "tasks": task_list
            },
            "message": "Tasks retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error details: {e}")
        logger.error(f"Error retrieving user tasks: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)