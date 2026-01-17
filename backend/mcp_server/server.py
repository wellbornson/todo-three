"""
MCP (Model Context Protocol) Server
This module sets up the tools that the AI agent can use to interact with the todo system.
Since we're implementing a simplified version, we'll register our tools directly.
"""

from typing import Dict, Any, Callable
from mcp_server.tools import MCP_TOOLS


class MCPServer:
    """
    A simplified MCP server that registers and executes tools for the AI agent.
    """
    
    def __init__(self):
        self.tools: Dict[str, Callable] = {}
        self._register_tools()
    
    def _register_tools(self):
        """Register all available tools."""
        for tool_name, tool_func in MCP_TOOLS.items():
            self.tools[tool_name] = tool_func
            print(f"Registered tool: {tool_name}")
    
    def execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a tool with the given arguments.
        
        Args:
            tool_name: Name of the tool to execute
            **kwargs: Arguments to pass to the tool
            
        Returns:
            Result of the tool execution
        """
        if tool_name not in self.tools:
            return {
                "success": False,
                "message": f"Tool '{tool_name}' not found"
            }
        
        try:
            result = self.tools[tool_name](**kwargs)
            return result
        except Exception as e:
            return {
                "success": False,
                "message": f"Error executing tool '{tool_name}': {str(e)}"
            }
    
    def get_available_tools(self) -> list:
        """Get a list of available tool names."""
        return list(self.tools.keys())


# Global MCP server instance
mcp_server = MCPServer()


def get_mcp_server():
    """Get the global MCP server instance."""
    return mcp_server