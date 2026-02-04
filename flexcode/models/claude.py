"""Claude model implementation using Anthropic API."""

import logging
from typing import List, Dict, Any, Optional
from anthropic import Anthropic, AnthropicError
from .base import BaseModel

logger = logging.getLogger(__name__)


class ClaudeModel(BaseModel):
    """Implementation for Claude models via Anthropic API."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Claude model.

        Args:
            config: Configuration dictionary with 'api_key' and optional 'model'
        """
        super().__init__(config)
        self.validate_config(["api_key"])

        self.api_key = config["api_key"]
        self.model = config.get("model", "claude-3-5-sonnet-20241022")
        self.max_tokens = config.get("max_tokens", 4096)

        try:
            self.client = Anthropic(api_key=self.api_key)
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic client: {e}")
            raise

    def generate(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from Claude.

        Args:
            messages: List of message dictionaries
            tools: Optional list of tool definitions
            stream: Whether to stream the response
            **kwargs: Additional parameters

        Returns:
            Response dictionary with content, tool_calls, and metadata
        """
        try:
            # Extract system message if present
            system_message = None
            formatted_messages = []

            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    formatted_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })

            # Prepare API call parameters
            api_params = {
                "model": self.model,
                "messages": formatted_messages,
                "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            }

            if system_message:
                api_params["system"] = system_message

            if tools:
                api_params["tools"] = tools

            # Make API call
            response = self.client.messages.create(**api_params)

            # Parse response
            content = ""
            tool_calls = []

            for block in response.content:
                if block.type == "text":
                    content += block.text
                elif block.type == "tool_use":
                    tool_calls.append({
                        "id": block.id,
                        "name": block.name,
                        "arguments": block.input
                    })

            return {
                "content": content,
                "tool_calls": tool_calls,
                "finish_reason": response.stop_reason,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                },
                "raw_response": response
            }

        except AnthropicError as e:
            logger.error(f"Anthropic API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Claude generation: {e}")
            raise

    def supports_tools(self) -> bool:
        """Claude supports tool/function calling."""
        return True

    def get_model_name(self) -> str:
        """Get the Claude model identifier."""
        return f"Claude ({self.model})"
