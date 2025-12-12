"""
Agent request and response schemas.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class ExecutionStep(BaseModel):
    """Single step in agent execution trace."""
    step_number: int = Field(..., description="Step sequence number")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Step timestamp")
    action: str = Field(..., description="Action taken (tool_call, reasoning, final_answer)")
    tool_name: Optional[str] = Field(default=None, description="Tool name if action is tool_call")
    tool_arguments: Optional[Dict[str, Any]] = Field(default=None, description="Tool arguments")
    tool_result: Optional[Any] = Field(default=None, description="Tool result")
    reasoning: Optional[str] = Field(default=None, description="Agent reasoning for this step")
    error: Optional[str] = Field(default=None, description="Error message if step failed")


class AgentResult(BaseModel):
    """Final result from agent execution."""
    status: str = Field(..., description="Execution status (success, error, partial)")
    output: str = Field(..., description="Final output/answer from agent")
    trace: List[ExecutionStep] = Field(..., description="Execution trace with all steps")
    execution_time: float = Field(..., description="Total execution time in seconds")


class RunTaskRequest(BaseModel):
    """Request to run an agent task."""
    goal: str = Field(..., description="Natural language task goal")
    context: Optional[str] = Field(default=None, description="Optional additional context")
    tools: Optional[List[str]] = Field(default=None, description="Optional list of tool names to use")
    max_steps: int = Field(default=10, description="Maximum number of execution steps")


class RunTaskResponse(BaseModel):
    """Response from running an agent task."""
    result: AgentResult = Field(..., description="Agent execution result")
