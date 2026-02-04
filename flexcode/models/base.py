"""Abstract base class for all model implementations."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Generator


class BaseModel(ABC):
    """Abstract base class that all model implementations must inherit from."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the model with configuration.

        Args:
            config: Dictionary containing model-specific configuration
        """
        self.config = config
        self.name = self.__class__.__name__

    @abstractmethod
    def generate(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from the model.

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            tools: Optional list of tool definitions for function calling
            stream: Whether to stream the response
            **kwargs: Additional model-specific parameters

        Returns:
            Dictionary containing the model's response with keys:
            - content: The text response
            - tool_calls: List of tool calls if any
            - finish_reason: Reason for completion
            - usage: Token usage information
        """
        pass

    @abstractmethod
    def supports_tools(self) -> bool:
        """
        Check if this model supports tool/function calling.

        Returns:
            True if the model supports tools, False otherwise
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """
        Get the name/identifier of the model.

        Returns:
            String identifier for the model
        """
        pass

    def format_tool_call(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """
        Format a tool call for display.

        Args:
            tool_name: Name of the tool being called
            arguments: Arguments passed to the tool

        Returns:
            Formatted string representation
        """
        return f"Calling {tool_name} with arguments: {arguments}"

    def validate_config(self, required_keys: List[str]) -> None:
        """
        Validate that required configuration keys are present.

        Args:
            required_keys: List of required configuration keys

        Raises:
            ValueError: If any required key is missing
        """
        missing = [key for key in required_keys if key not in self.config]
        if missing:
            raise ValueError(
                f"{self.name} missing required configuration: {', '.join(missing)}"
            )
