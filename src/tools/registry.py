"""
MCP-Style Tool Registry

Implements a Model Context Protocol-inspired architecture for modular,
independently callable building management tools.
"""

import json
from typing import Dict, Any, Callable, Optional, List
from datetime import datetime
from functools import wraps

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import setup_logging

logger = setup_logging("tools.registry")


class ToolResult:
    """Standardized result from a tool execution."""
    
    def __init__(self, success: bool, data: Any, tool_name: str, message: str = ""):
        self.success = success
        self.data = data
        self.tool_name = tool_name
        self.message = message
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "tool_name": self.tool_name,
            "message": self.message,
            "data": self.data,
            "timestamp": self.timestamp,
        }


class ToolRegistry:
    """
    MCP-inspired tool registry for building management operations.
    
    Tools are registered with metadata (name, description, parameters)
    and can be called independently by the AI agent or controller.
    """

    def __init__(self):
        """Initialize the tool registry."""
        self._tools: Dict[str, Dict[str, Any]] = {}
        self._call_log: List[Dict[str, Any]] = []
        logger.info("MCP Tool Registry initialized")

    def register(
        self,
        name: str,
        description: str,
        parameters: Dict[str, str],
        handler: Callable,
    ) -> None:
        """
        Register a new tool.
        
        Args:
            name: Unique tool name.
            description: Human-readable description.
            parameters: Dict of param_name -> param_description.
            handler: The callable function.
        """
        self._tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters,
            "handler": handler,
            "registered_at": datetime.now().isoformat(),
            "call_count": 0,
        }
        logger.info(f"Tool registered: {name}")

    def call(self, name: str, **kwargs) -> ToolResult:
        """
        Execute a registered tool.
        
        Args:
            name: Tool name to call.
            **kwargs: Arguments to pass to the tool handler.
            
        Returns:
            ToolResult with execution outcome.
        """
        if name not in self._tools:
            logger.error(f"Tool not found: {name}")
            return ToolResult(
                success=False,
                data=None,
                tool_name=name,
                message=f"Tool '{name}' is not registered",
            )
        
        tool = self._tools[name]
        start_time = datetime.now()
        
        try:
            result_data = tool["handler"](**kwargs)
            tool["call_count"] += 1
            
            log_entry = {
                "tool": name,
                "args": {k: str(v)[:100] for k, v in kwargs.items()},
                "success": True,
                "timestamp": start_time.isoformat(),
            }
            self._call_log.append(log_entry)
            
            logger.info(f"Tool '{name}' executed successfully")
            
            return ToolResult(
                success=True,
                data=result_data,
                tool_name=name,
                message=f"Tool '{name}' executed successfully",
            )
            
        except Exception as e:
            logger.error(f"Tool '{name}' failed: {e}")
            
            self._call_log.append({
                "tool": name,
                "args": {k: str(v)[:100] for k, v in kwargs.items()},
                "success": False,
                "error": str(e),
                "timestamp": start_time.isoformat(),
            })
            
            return ToolResult(
                success=False,
                data=None,
                tool_name=name,
                message=f"Tool '{name}' failed: {e}",
            )

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools with metadata."""
        return [
            {
                "name": t["name"],
                "description": t["description"],
                "parameters": t["parameters"],
                "call_count": t["call_count"],
            }
            for t in self._tools.values()
        ]

    def get_call_log(self) -> List[Dict[str, Any]]:
        """Get the complete tool call log."""
        return self._call_log

    def get_tool_schema(self) -> List[Dict[str, Any]]:
        """
        Get tool schemas in a format suitable for LLM function calling.
        
        Returns:
            List of tool schema definitions.
        """
        schemas = []
        for tool in self._tools.values():
            schemas.append({
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "parameters": {
                        "type": "object",
                        "properties": {
                            k: {"type": "string", "description": v}
                            for k, v in tool["parameters"].items()
                        },
                    },
                },
            })
        return schemas
