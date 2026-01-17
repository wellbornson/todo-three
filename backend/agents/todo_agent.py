"""
AI Agent for the Todo Chatbot
This module configures the OpenAI agent with custom prompt and tools.
"""
import re
from typing import Dict, Any, List
from openai import OpenAI
from mcp_server.server import get_mcp_server
from database.session import get_session
from database.crud import get_messages_by_conversation, create_message
from database.models import MessageBase


class TodoAgent:
    """
    AI Agent that handles natural language processing and tool execution for the todo chatbot.
    """
    
    def __init__(self):
        from config.settings import settings
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.mcp_server = get_mcp_server()
        self.system_prompt = """You are a helpful Todo assistant. Analyze user message, detect intent, use one or more tools if needed, respond friendly. For deletes/updates without id, list first and ask for clarification if ambiguous. User_id is always required."""
    
    def process_message(self, user_id: str, conversation_id: str, user_message: str) -> str:
        """
        Process a user message and return an AI response.
        
        Args:
            user_id: ID of the user
            conversation_id: ID of the conversation
            user_message: Message from the user
            
        Returns:
            AI-generated response
        """
        # Get conversation history
        with get_session() as session:
            messages = get_messages_by_conversation(session, conversation_id, user_id, limit=20)
            
            # Build message history for the AI
            ai_messages = [{"role": "system", "content": self.system_prompt}]
            
            for msg in messages:
                role = msg.role
                if role == "assistant":
                    role = "assistant"
                elif role == "user":
                    role = "user"
                else:
                    role = "system"
                    
                ai_messages.append({"role": role, "content": msg.content})
            
            # Add the current user message
            ai_messages.append({"role": "user", "content": user_message})
        
        # Call the OpenAI API
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=ai_messages,
                tools=self._get_tools_for_openai(),
                tool_choice="auto"
            )
            
            # Process the response
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
            
            if tool_calls:
                # Execute the tools
                tool_results = []
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = eval(tool_call.function.arguments)  # Note: In production, use json.loads
                    
                    # Add user_id to all function calls
                    function_args["user_id"] = user_id
                    
                    # Execute the tool
                    result = self.mcp_server.execute_tool(function_name, **function_args)
                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": str(result)
                    })
                
                # Get final response after tool execution
                final_response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=ai_messages + [response_message] + tool_results
                )
                
                return final_response.choices[0].message.content
            else:
                # No tools needed, return the response directly
                return response_message.content
                
        except Exception as e:
            return f"Sorry, I encountered an error processing your request: {str(e)}"
    
    def _get_tools_for_openai(self) -> List[Dict[str, Any]]:
        """
        Get the tools in the format expected by OpenAI.
        
        Returns:
            List of tool definitions for OpenAI
        """
        tools = []
        
        # Define each tool in the format expected by OpenAI
        tools.append({
            "type": "function",
            "function": {
                "name": "add_task",
                "description": "Create a new task in the database",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "ID of the user creating the task"},
                        "title": {"type": "string", "description": "Title of the task"},
                        "description": {"type": "string", "description": "Detailed description of the task"}
                    },
                    "required": ["user_id", "title"]
                }
            }
        })
        
        tools.append({
            "type": "function",
            "function": {
                "name": "list_tasks",
                "description": "Query and return tasks from the database with optional filters",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "ID of the user whose tasks to list"},
                        "status": {"type": "string", "description": "Filter by task status (all, completed, pending)"},
                        "limit": {"type": "integer", "description": "Maximum number of tasks to return"}
                    },
                    "required": ["user_id"]
                }
            }
        })
        
        tools.append({
            "type": "function",
            "function": {
                "name": "complete_task",
                "description": "Update a task's status to completed",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "ID of the user whose task to complete"},
                        "task_id": {"type": "string", "description": "ID of the task to complete"}
                    },
                    "required": ["user_id", "task_id"]
                }
            }
        })
        
        tools.append({
            "type": "function",
            "function": {
                "name": "delete_task",
                "description": "Remove a task from the database",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "ID of the user whose task to delete"},
                        "task_id": {"type": "string", "description": "ID of the task to delete"}
                    },
                    "required": ["user_id", "task_id"]
                }
            }
        })
        
        tools.append({
            "type": "function",
            "function": {
                "name": "update_task",
                "description": "Update the title and/or description of a task",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string", "description": "ID of the user whose task to update"},
                        "task_id": {"type": "string", "description": "ID of the task to update"},
                        "title": {"type": "string", "description": "New title for the task"},
                        "description": {"type": "string", "description": "New description for the task"}
                    },
                    "required": ["user_id", "task_id"]
                }
            }
        })
        
        return tools


# Global agent instance
todo_agent = TodoAgent()


def get_todo_agent():
    """Get the global todo agent instance."""
    return todo_agent