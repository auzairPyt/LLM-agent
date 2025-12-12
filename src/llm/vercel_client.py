"""
Vercel AI SDK-compatible LLM client implementation.
Using OpenAI client as the communication layer (Vercel AI SDK pattern).
"""
import json
from typing import Any, Dict, List, Optional
from openai import AsyncOpenAI
from src.llm.base import BaseLLMClient
from src.config.settings import settings


class VercelAIClient(BaseLLMClient):
    """
    LLM client using Vercel AI SDK pattern via OpenAI.
    This implementation follows the Vercel AI SDK v5 architecture.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """
        Initialize the Vercel AI SDK client.

        Args:
            api_key: OpenAI API key (uses settings if not provided)
            model: Model name (uses settings if not provided)
            base_url: Optional base URL for API (for compatible endpoints)
        """
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        self.base_url = base_url or settings.openai_base_url

        # Initialize OpenAI client (Vercel AI SDK communication layer)
        client_kwargs = {"api_key": self.api_key}
        if self.base_url:
            client_kwargs["base_url"] = self.base_url

        self.client = AsyncOpenAI(**client_kwargs)

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a response using the Vercel AI SDK pattern.

        Args:
            messages: List of message dictionaries
            tools: Optional list of tool definitions
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Structured response with content and tool calls
        """
        try:
            # Build request parameters
            request_params = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            }

            if max_tokens:
                request_params["max_tokens"] = max_tokens

            if tools:
                request_params["tools"] = tools
                request_params["tool_choice"] = "auto"

            # Call OpenAI API (Vercel AI SDK communication layer)
            response = await self.client.chat.completions.create(**request_params)

            # Extract response data
            message = response.choices[0].message
            finish_reason = response.choices[0].finish_reason

            # Parse tool calls if present
            tool_calls = []
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    tool_calls.append({
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": json.loads(tool_call.function.arguments)
                        }
                    })

            return {
                "content": message.content or "",
                "tool_calls": tool_calls,
                "finish_reason": finish_reason,
                "raw_response": message
            }

        except Exception as e:
            raise RuntimeError(f"LLM generation failed: {str(e)}") from e

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ):
        """
        Stream a response using the Vercel AI SDK pattern.

        Args:
            messages: List of message dictionaries
            tools: Optional list of tool definitions
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Yields:
            Response chunks
        """
        try:
            request_params = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "stream": True
            }

            if max_tokens:
                request_params["max_tokens"] = max_tokens

            if tools:
                request_params["tools"] = tools
                request_params["tool_choice"] = "auto"

            stream = await self.client.chat.completions.create(**request_params)

            async for chunk in stream:
                yield chunk

        except Exception as e:
            raise RuntimeError(f"LLM streaming failed: {str(e)}") from e
