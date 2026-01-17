"""
Basic tests for the AI-Powered Todo Chatbot backend components
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from uuid import UUID

from ..main import app
from ..database.models import Task, Conversation, Message
from ..mcp_server.tools import add_task, list_tasks, complete_task, delete_task, update_task


client = TestClient(app)


def test_root_endpoint():
    """Test the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "AI-Powered Todo Chatbot API is running!"


def test_health_check():
    """Test basic health check."""
    response = client.get("/docs")  # FastAPI auto-generates docs
    assert response.status_code in [200, 307]  # Might redirect to /docs/


@patch('backend.mcp_server.tools.create_task')
@patch('backend.database.session.get_session')
def test_add_task_function(mock_session, mock_create_task):
    """Test the add_task MCP tool function."""
    # Mock the session and return value
    mock_session.return_value.__enter__.return_value = MagicMock()
    mock_task = Task(
        user_id="test_user",
        title="Test Task",
        description="Test Description",
        completed=False
    )
    mock_task.id = "123e4567-e89b-12d3-a456-426614174000"
    mock_create_task.return_value = mock_task
    
    result = add_task("test_user", "Test Task", "Test Description")
    
    assert result["success"] is True
    assert result["task_id"] is not None
    assert "Test Task" in result["message"]


@patch('backend.mcp_server.tools.get_tasks_by_user')
@patch('backend.database.session.get_session')
def test_list_tasks_function(mock_session, mock_get_tasks):
    """Test the list_tasks MCP tool function."""
    # Mock the session and return value
    mock_session.return_value.__enter__.return_value = MagicMock()
    
    # Create mock tasks
    mock_task = Task(
        user_id="test_user",
        title="Test Task",
        description="Test Description",
        completed=False
    )
    mock_task.id = UUID("123e4567-e89b-12d3-a456-426614174000")
    mock_get_tasks.return_value = [mock_task]
    
    result = list_tasks("test_user", "all", 10)
    
    assert result["success"] is True
    assert len(result["tasks"]) == 1
    assert result["tasks"][0]["title"] == "Test Task"


@patch('backend.mcp_server.tools.get_task_by_id')
@patch('backend.mcp_server.tools.update_task')
@patch('backend.database.session.get_session')
def test_complete_task_function(mock_session, mock_update_task, mock_get_task):
    """Test the complete_task MCP tool function."""
    # Mock the session and return values
    mock_session.return_value.__enter__.return_value = MagicMock()
    
    mock_task = Task(
        user_id="test_user",
        title="Test Task",
        description="Test Description",
        completed=False
    )
    mock_task.id = UUID("123e4567-e89b-12d3-a456-426614174000")
    mock_get_task.return_value = mock_task
    mock_updated_task = Task(
        user_id="test_user",
        title="Test Task",
        description="Test Description",
        completed=True
    )
    mock_updated_task.id = UUID("123e4567-e89b-12d3-a456-426614174000")
    mock_update_task.return_value = mock_updated_task
    
    result = complete_task("test_user", str(mock_task.id))
    
    assert result["success"] is True
    assert "marked as completed" in result["message"]


@patch('backend.mcp_server.tools.get_task_by_id')
@patch('backend.mcp_server.tools.delete_task')
@patch('backend.database.session.get_session')
def test_delete_task_function(mock_session, mock_delete_task, mock_get_task):
    """Test the delete_task MCP tool function."""
    # Mock the session and return values
    mock_session.return_value.__enter__.return_value = MagicMock()
    
    mock_task = Task(
        user_id="test_user",
        title="Test Task to Delete",
        description="Test Description",
        completed=False
    )
    mock_task.id = UUID("123e4567-e89b-12d3-a456-426614174000")
    mock_get_task.return_value = mock_task
    mock_delete_task.return_value = True
    
    result = delete_task("test_user", str(mock_task.id))
    
    assert result["success"] is True
    assert "deleted successfully" in result["message"]


@patch('backend.mcp_server.tools.get_task_by_id')
@patch('backend.mcp_server.tools.update_task')
@patch('backend.database.session.get_session')
def test_update_task_function(mock_session, mock_update_task, mock_get_task):
    """Test the update_task MCP tool function."""
    # Mock the session and return values
    mock_session.return_value.__enter__.return_value = MagicMock()
    
    mock_task = Task(
        user_id="test_user",
        title="Old Task Title",
        description="Old Description",
        completed=False
    )
    mock_task.id = UUID("123e4567-e89b-12d3-a456-426614174000")
    mock_get_task.return_value = mock_task
    
    mock_updated_task = Task(
        user_id="test_user",
        title="New Task Title",
        description="New Description",
        completed=False
    )
    mock_updated_task.id = UUID("123e4567-e89b-12d3-a456-426614174000")
    mock_update_task.return_value = mock_updated_task
    
    result = update_task("test_user", str(mock_task.id), "New Task Title", "New Description")
    
    assert result["success"] is True
    assert "updated successfully" in result["message"]


def test_invalid_uuid_handling():
    """Test that invalid UUIDs are handled properly."""
    result = complete_task("test_user", "invalid-uuid")
    
    assert result["success"] is False
    assert "Invalid task ID" in result["message"]


if __name__ == "__main__":
    pytest.main([__file__])