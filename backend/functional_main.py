"""
Enhanced working backend for the AI-Powered Todo Chatbot
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import re
import json
from datetime import datetime
from uuid import uuid4

# In-memory storage for tasks and conversations (in production, use a database)
tasks_storage = {}
conversations_storage = {}

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    success: bool
    data: dict
    message: str

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Todo Chatbot API",
    description="API for the AI-Powered Todo Chatbot",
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
            task_id = str(uuid4())
            
            # Create task
            task = {
                "id": task_id,
                "user_id": user_id,
                "title": task_description,
                "description": f"Task created from: {message}",
                "completed": False,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Store task
            if user_id not in tasks_storage:
                tasks_storage[user_id] = {}
            tasks_storage[user_id][task_id] = task
            
            return f"Task '{task_description}' has been added to your list!"
        
        return "I understood you wanted to add something, but I couldn't identify what. Please be more specific."
    
    elif "show" in message_lower or "list" in message_lower or "my tasks" in message_lower:
        # Retrieve user's tasks
        user_tasks = tasks_storage.get(user_id, {})
        if not user_tasks:
            return "You don't have any tasks yet. Add some tasks first!"
        
        task_list = []
        for task_id, task in user_tasks.items():
            status = "✓" if task["completed"] else "○"
            task_list.append(f"{status} {task['title']}")
        
        return f"Here are your tasks:\n" + "\n".join([f"- {task}" for task in task_list])
    
    elif "complete" in message_lower or "done" in message_lower:
        # Mark task as complete
        task_match = re.search(r'(?:complete|done|finish)\s+(.+?)(?:\s+task|$)', message_lower)
        if task_match:
            task_query = task_match.group(1).strip()
            
            user_tasks = tasks_storage.get(user_id, {})
            for task_id, task in user_tasks.items():
                if task_query.lower() in task["title"].lower():
                    task["completed"] = True
                    task["updated_at"] = datetime.utcnow().isoformat()
                    return f"Task '{task['title']}' has been marked as completed!"
            
            return f"I couldn't find a task matching '{task_query}'. Here are your tasks:\n" + \
                   "\n".join([f"- {task['title']}" for task in user_tasks.values()])
        
        return "I understood you wanted to complete a task, but I couldn't identify which one. Please specify the task name."
    
    elif "hello" in message_lower or "hi" in message_lower or "hey" in message_lower:
        return "Hello! I'm your AI Todo Assistant. You can ask me to add tasks, show your tasks, or mark tasks as complete."
    
    else:
        # Default response for unrecognized commands
        return f"I received your message: '{message}'. I can help you manage your tasks. Try saying 'Add buy groceries to my list' or 'Show me my tasks'."


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {"message": "AI-Powered Todo Chatbot API is running!"}


@app.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: str, request: ChatRequest):
    """
    Main chat endpoint for natural language interactions with the AI agent.
    """
    try:
        # Get or create conversation
        conversation_id = request.conversation_id
        if not conversation_id:
            conversation_id = str(uuid4())
            
            # Create new conversation
            conversation = {
                "id": conversation_id,
                "user_id": user_id,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            if user_id not in conversations_storage:
                conversations_storage[user_id] = {}
            conversations_storage[user_id][conversation_id] = conversation
        else:
            # Verify conversation exists
            user_conversations = conversations_storage.get(user_id, {})
            if conversation_id not in user_conversations:
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            # Update conversation timestamp
            user_conversations[conversation_id]["updated_at"] = datetime.utcnow().isoformat()

        # Process the message with AI
        ai_response = process_ai_response(user_id, request.message)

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
        # Verify conversation belongs to user
        user_conversations = conversations_storage.get(user_id, {})
        if conversation_id not in user_conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")

        # For simplicity, we're not storing messages in this example
        # In a real implementation, you would retrieve stored messages
        
        return {
            "success": True,
            "data": {
                "conversation": {
                    "id": conversation_id,
                    "user_id": user_id,
                    "created_at": user_conversations[conversation_id]["created_at"],
                    "updated_at": user_conversations[conversation_id]["updated_at"]
                },
                "messages": []  # Empty since we're not storing messages in this example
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
        user_conversations = conversations_storage.get(user_id, {})
        
        conversation_list = []
        for conv_id, conv_data in user_conversations.items():
            conversation_list.append({
                "id": conv_id,
                "user_id": user_id,
                "created_at": conv_data["created_at"],
                "updated_at": conv_data["updated_at"]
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
        user_tasks = tasks_storage.get(user_id, {})
        
        task_list = []
        for task_id, task in user_tasks.items():
            task_list.append({
                "id": task_id,
                "user_id": task["user_id"],
                "title": task["title"],
                "description": task["description"],
                "completed": task["completed"],
                "created_at": task["created_at"],
                "updated_at": task.get("updated_at", task["created_at"])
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