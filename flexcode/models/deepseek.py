"""DeepSeek model implementation using OpenAI-compatible API."""

import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI, OpenAIError
from .base import BaseModel

logger = logging.getLogger(__name__)


class DeepSeekModel(BaseModel):
    """Implementation for DeepSeek models via OpenAI-compatible API."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize DeepSeek model.

        Args:
            config: Configuration dictionary with 'api_key' and optional 'model', 'base_url'
        """
        super().__init__(config)
        self.validate_config(["api_key"])

        self.api_key = config["api_key"]
        self.model = config.get("model", "deepseek-chat")
        self.base_url = config.get("base_url", "https://api.deepseek.com")
        self.max_tokens = config.get("max_tokens", 4096)

        try:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
        except Exception as e:
            logger.error(f"Failed to initialize DeepSeek client: {e}")
            raise

    def generate(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from DeepSeek.

        Args:
            messages: List of message dictionaries
            tools: Optional list of tool definitions
            stream: Whether to stream the response
            **kwargs: Additional parameters

        Returns:
            Response dictionary with content, tool_calls, and metadata
        """
        try:
            # Format messages for OpenAI API
            formatted_messages = []
            for msg in messages:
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

            if tools:
                # Convert tools to OpenAI format
                api_params["tools"] = [
                    {
                        "type": "function",
                        "function": tool
                    }
                    for tool in tools
                ]

            # Make API call
            response = self.client.chat.completions.create(**api_params)

            # Parse response
            message = response.choices[0].message
            content = message.content or ""
            tool_calls = []

            if message.tool_calls:
                for tool_call in message.tool_calls:
                    import json
                    tool_calls.append({
                        "id": tool_call.id,
                        "name": tool_call.function.name,
                        "arguments": json.loads(tool_call.function.arguments)
                    })

            return {
                "content": content,
                "tool_calls": tool_calls,
                "finish_reason": response.choices[0].finish_reason,
                "usage": {
                    "input_tokens": response.usage.prompt_tokens,
                    "output_tokens": response.usage.completion_tokens
                },
                "raw_response": response
            }

        except OpenAIError as e:
            logger.error(f"DeepSeek API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in DeepSeek generation: {e}")
            raise

    def supports_tools(self) -> bool:
        """DeepSeek supports tool/function calling."""
        return True

    def get_model_name(self) -> str:
        """Get the DeepSeek model identifier."""
        return f"DeepSeek ({self.model})"
