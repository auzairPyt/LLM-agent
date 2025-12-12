"""
Execution trace logging for agent.
"""
import json
from typing import Any, Dict, List
from datetime import datetime
from src.schemas.agent_schemas import ExecutionStep


class TraceLogger:
    """Logger for agent execution traces."""

    @staticmethod
    def format_step(step: ExecutionStep) -> str:
        """
        Format an execution step for logging.

        Args:
            step: ExecutionStep to format

        Returns:
            Formatted string representation
        """
        timestamp = step.timestamp.isoformat()
        output = f"[Step {step.step_number}] {timestamp} - {step.action.upper()}"

        if step.tool_name:
            output += f"\n  Tool: {step.tool_name}"

        if step.tool_arguments:
            output += f"\n  Arguments: {json.dumps(step.tool_arguments, indent=2)}"

        if step.reasoning:
            output += f"\n  Reasoning: {step.reasoning}"

        if step.tool_result is not None:
            result_str = json.dumps(step.tool_result, indent=2) if isinstance(step.tool_result, dict) else str(step.tool_result)
            output += f"\n  Result: {result_str}"

        if step.error:
            output += f"\n  Error: {step.error}"

        return output

    @staticmethod
    def format_trace(steps: List[ExecutionStep]) -> str:
        """
        Format entire execution trace.

        Args:
            steps: List of execution steps

        Returns:
            Formatted trace string
        """
        if not steps:
            return "No execution steps recorded."

        trace_parts = ["=== Execution Trace ===\n"]
        for step in steps:
            trace_parts.append(TraceLogger.format_step(step))
            trace_parts.append("\n" + "-" * 80 + "\n")

        return "\n".join(trace_parts)

    @staticmethod
    def trace_to_dict(steps: List[ExecutionStep]) -> List[Dict[str, Any]]:
        """
        Convert trace to dictionary format.

        Args:
            steps: List of execution steps

        Returns:
            List of step dictionaries
        """
        return [step.model_dump() for step in steps]

    @staticmethod
    def save_trace(steps: List[ExecutionStep], filename: str):
        """
        Save trace to a JSON file.

        Args:
            steps: List of execution steps
            filename: Output filename
        """
        trace_dict = {
            "timestamp": datetime.utcnow().isoformat(),
            "total_steps": len(steps),
            "steps": TraceLogger.trace_to_dict(steps)
        }

        with open(filename, 'w') as f:
            json.dump(trace_dict, f, indent=2, default=str)

    @staticmethod
    def print_trace(steps: List[ExecutionStep]):
        """
        Print trace to console.

        Args:
            steps: List of execution steps
        """
        print(TraceLogger.format_trace(steps))
