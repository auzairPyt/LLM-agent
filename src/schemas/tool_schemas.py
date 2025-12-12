"""
Tool schema definitions for agent tools.
"""
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    """Schema for a single tool parameter."""
    type: str = Field(..., description="Parameter type (string, number, boolean, etc.)")
    description: str = Field(..., description="Parameter description")
    required: bool = Field(default=True, description="Whether parameter is required")
    enum: Optional[list] = Field(default=None, description="Allowed values if parameter is an enum")


class ToolSchema(BaseModel):
    """Schema definition for a tool."""
    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    parameters: Dict[str, ToolParameter] = Field(..., description="Tool parameters schema")


class ToolCallRequest(BaseModel):
    """Request to call a specific tool."""
    tool_name: str = Field(..., description="Name of the tool to call")
    arguments: Dict[str, Any] = Field(..., description="Arguments to pass to the tool")


class ToolCallResult(BaseModel):
    """Result from a tool call."""
    tool_name: str = Field(..., description="Name of the tool that was called")
    success: bool = Field(..., description="Whether the tool call succeeded")
    result: Any = Field(default=None, description="Tool execution result")
    error: Optional[str] = Field(default=None, description="Error message if call failed")
