"""
Extended MCP (Model Context Protocol) tools for the AI agent to interact with the todo system.
Each tool corresponds to a specific action the AI agent can take.
Includes hooks for advanced features like due dates and recurring tasks.
"""
from typing import Dict, Any, Optional
from uuid import UUID
try:
    # For when this module is imported as part of the package
    from ..database.session import get_session
    from ..database.crud import (
        create_task, get_task_by_id, get_tasks_by_user, update_task, delete_task,
        create_conversation, get_conversation_by_id, get_conversations_by_user,
        create_message, get_messages_by_conversation
    )
    from ..database.models import TaskBase
except ImportError:
    # For when this module is run directly or as a standalone script
    from database.session import get_session
    from database.crud import (
        create_task, get_task_by_id, get_tasks_by_user, update_task, delete_task,
        create_conversation, get_conversation_by_id, get_conversations_by_user,
        create_message, get_messages_by_conversation
    )
    from database.models import TaskBase


def add_task(user_id: str, title: str, description: Optional[str] = None, 
             due_at: Optional[str] = None, category: Optional[str] = None,
             tags: Optional[list] = None, cron_expression: Optional[str] = None) -> Dict[str, Any]:
    """
    Create a new task in the database.
    
    Args:
        user_id: ID of the user creating the task
        title: Title of the task
        description: Optional description of the task
        due_at: Optional due date for the task (ISO format string)
        category: Optional category for the task
        tags: Optional list of tags for the task
        cron_expression: Optional CRON expression for recurring tasks
        
    Returns:
        Dictionary with success status, task ID, and message
    """
    try:
        with get_session() as session:
            # Prepare task data
            task_data = {
                "user_id": user_id,
                "title": title,
                "description": description,
                "completed": False
            }
            
            # Add advanced fields if provided
            if due_at:
                from datetime import datetime
                task_data["due_at"] = datetime.fromisoformat(due_at.replace('Z', '+00:00'))
            if category:
                task_data["category"] = category
            if tags:
                import json
                task_data["tags"] = json.dumps(tags)
            if cron_expression:
                task_data["cron_expression"] = cron_expression
                task_data["is_recurring"] = True
            
            task_base = TaskBase(**task_data)
            task = create_task(session, task_base)
            
            return {
                "success": True,
                "task_id": str(task.id),
                "message": f"Task '{task.title}' created successfully"
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error creating task: {str(e)}"
        }


def list_tasks(user_id: str, status: str = "all", limit: int = 10, 
               category: Optional[str] = None, completed: Optional[bool] = None) -> Dict[str, Any]:
    """
    Query and return tasks from the database with optional filters.
    
    Args:
        user_id: ID of the user whose tasks to list
        status: Filter by task status ("all", "completed", "pending") - defaults to "all"
        limit: Maximum number of tasks to return - defaults to 10
        category: Filter by category
        completed: Filter by completion status (overrides status param if set)
        
    Returns:
        Dictionary with success status, tasks list, and total count
    """
    try:
        with get_session() as session:
            # Determine status based on parameters
            effective_status = status
            if completed is not None:
                effective_status = "completed" if completed else "pending"
            
            tasks = get_tasks_by_user(session, user_id, effective_status, limit)
            
            # Apply additional filters
            if category:
                tasks = [task for task in tasks if task.category == category]
            
            task_list = []
            for task in tasks:
                task_dict = {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                }
                
                # Add advanced fields if they exist
                if task.due_at:
                    task_dict["due_at"] = task.due_at.isoformat()
                if task.category:
                    task_dict["category"] = task.category
                if task.tags:
                    import json
                    task_dict["tags"] = json.loads(task.tags)
                if task.is_recurring and task.cron_expression:
                    task_dict["is_recurring"] = True
                    task_dict["cron_expression"] = task.cron_expression
                
                task_list.append(task_dict)
                
            return {
                "success": True,
                "tasks": task_list,
                "total_count": len(task_list)
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error listing tasks: {str(e)}"
        }


def complete_task(user_id: str, task_id: str) -> Dict[str, Any]:
    """
    Update a task's status to completed.
    
    Args:
        user_id: ID of the user whose task to complete
        task_id: ID of the task to complete
        
    Returns:
        Dictionary with success status and message
    """
    try:
        with get_session() as session:
            # Validate UUID
            try:
                uuid_obj = UUID(task_id)
            except ValueError:
                return {
                    "success": False,
                    "message": f"Invalid task ID: {task_id}"
                }
                
            task = get_task_by_id(session, uuid_obj, user_id)
            if not task:
                return {
                    "success": False,
                    "message": f"Task with ID {task_id} not found for user {user_id}"
                }
                
            updated_task = update_task(session, uuid_obj, user_id, {"completed": True})
            if updated_task:
                return {
                    "success": True,
                    "message": f"Task '{updated_task.title}' marked as completed"
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to update task {task_id}"
                }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error completing task: {str(e)}"
        }


def delete_task(user_id: str, task_id: str) -> Dict[str, Any]:
    """
    Remove a task from the database.
    
    Args:
        user_id: ID of the user whose task to delete
        task_id: ID of the task to delete
        
    Returns:
        Dictionary with success status and message
    """
    try:
        with get_session() as session:
            # Validate UUID
            try:
                uuid_obj = UUID(task_id)
            except ValueError:
                return {
                    "success": False,
                    "message": f"Invalid task ID: {task_id}"
                }
                
            task = get_task_by_id(session, uuid_obj, user_id)
            if not task:
                return {
                    "success": False,
                    "message": f"Task with ID {task_id} not found for user {user_id}"
                }
                
            success = delete_task(session, uuid_obj, user_id)  # Note: This is recursive, should be fixed
            if success:
                return {
                    "success": True,
                    "message": f"Task '{task.title}' deleted successfully"
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to delete task {task_id}"
                }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error deleting task: {str(e)}"
        }


def update_task(user_id: str, task_id: str, title: Optional[str] = None, 
                description: Optional[str] = None, due_at: Optional[str] = None,
                category: Optional[str] = None, tags: Optional[list] = None) -> Dict[str, Any]:
    """
    Update the title and/or description of a task.
    
    Args:
        user_id: ID of the user whose task to update
        task_id: ID of the task to update
        title: New title for the task (optional)
        description: New description for the task (optional)
        due_at: New due date for the task (optional, ISO format string)
        category: New category for the task (optional)
        tags: New list of tags for the task (optional)
        
    Returns:
        Dictionary with success status and message
    """
    try:
        with get_session() as session:
            # Validate UUID
            try:
                uuid_obj = UUID(task_id)
            except ValueError:
                return {
                    "success": False,
                    "message": f"Invalid task ID: {task_id}"
                }
                
            # Prepare update data
            update_data = {}
            if title is not None:
                update_data["title"] = title
            if description is not None:
                update_data["description"] = description
            if due_at is not None:
                from datetime import datetime
                update_data["due_at"] = datetime.fromisoformat(due_at.replace('Z', '+00:00'))
            if category is not None:
                update_data["category"] = category
            if tags is not None:
                import json
                update_data["tags"] = json.dumps(tags)
                
            if not update_data:
                return {
                    "success": False,
                    "message": "No update parameters provided"
                }
                
            updated_task = update_task(session, uuid_obj, user_id, update_data)
            if updated_task:
                return {
                    "success": True,
                    "message": f"Task '{updated_task.title}' updated successfully"
                }
            else:
                return {
                    "success": False,
                    "message": f"Task with ID {task_id} not found for user {user_id}"
                }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error updating task: {str(e)}"
        }


# Dictionary mapping tool names to functions
MCP_TOOLS = {
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
    "delete_task": delete_task,
    "update_task": update_task
}