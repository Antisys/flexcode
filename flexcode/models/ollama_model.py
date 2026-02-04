"""Ollama model implementation for local models."""

import logging
from typing import List, Dict, Any, Optional
import ollama
from .base import BaseModel

logger = logging.getLogger(__name__)


class OllamaModel(BaseModel):
    """Implementation for Ollama local models."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Ollama model.

        Args:
            config: Configuration dictionary with 'model' and optional 'host'
        """
        super().__init__(config)
        self.validate_config(["model"])

        self.model = config["model"]
        self.host = config.get("host", "http://localhost:11434")
        self.max_tokens = config.get("max_tokens", 4096)

        try:
            # Test connection by listing models
            self.client = ollama.Client(host=self.host)
            self.client.list()
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            raise

    def generate(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from Ollama.

        Args:
            messages: List of message dictionaries
            tools: Optional list of tool definitions (limited support)
            stream: Whether to stream the response
            **kwargs: Additional parameters

        Returns:
            Response dictionary with content, tool_calls, and metadata
        """
        try:
            # Format messages for Ollama
            formatted_messages = []
            for msg in messages:
                formatted_messages.append({
                    "role": msg["role"] if msg["role"] != "system" else "system",
                    "content": msg["content"]
                })

            # Prepare API call parameters
            api_params = {
                "model": self.model,
                "messages": formatted_messages,
            }

            # Add tools if supported and provided
            if tools:
                api_params["tools"] = tools

            # Make API call
            response = self.client.chat(**api_params)

            # Parse response
            content = response.get("message", {}).get("content", "")
            tool_calls = []

            # Check for tool calls in response
            if "message" in response and "tool_calls" in response["message"]:
                for tool_call in response["message"]["tool_calls"]:
                    tool_calls.append({
                        "id": tool_call.get("id", ""),
                        "name": tool_call.get("function", {}).get("name", ""),
                        "arguments": tool_call.get("function", {}).get("arguments", {})
                    })

            return {
                "content": content,
                "tool_calls": tool_calls,
                "finish_reason": response.get("done_reason", "stop"),
                "usage": {
                    "input_tokens": response.get("prompt_eval_count", 0),
                    "output_tokens": response.get("eval_count", 0)
                },
                "raw_response": response
            }

        except Exception as e:
            logger.error(f"Ollama API error: {e}")
            raise

    def supports_tools(self) -> bool:
        """
        Ollama has limited tool support depending on the model.
        Some models like llama3.1, mistral, and qwen2.5 support tools.
        """
        # Models known to support tools
        tool_supporting_models = ["llama3.1", "llama3.2", "mistral", "qwen2.5"]
        return any(model in self.model.lower() for model in tool_supporting_models)

    def get_model_name(self) -> str:
        """Get the Ollama model identifier."""
        return f"Ollama ({self.model})"
