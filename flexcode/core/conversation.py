"""Conversation manager with context and tool execution."""

import logging
from typing import List, Dict, Any, Optional
from ..models.base import BaseModel
from ..tools.files import TOOL_FUNCTIONS as FILE_TOOLS, get_file_tools
from ..tools.bash import TOOL_FUNCTIONS as BASH_TOOLS, get_bash_tool
from ..tools.git import TOOL_FUNCTIONS as GIT_TOOLS, get_git_tools

logger = logging.getLogger(__name__)


class ConversationManager:
    """Manages multi-turn conversations with context and tool execution."""

    def __init__(self, model: BaseModel, system_prompt: str, max_context_messages: int = 20):
        """
        Initialize conversation manager.

        Args:
            model: The model to use for generation
            system_prompt: System prompt to set assistant behavior
            max_context_messages: Maximum number of messages to keep in context
        """
        self.model = model
        self.system_prompt = system_prompt
        self.max_context_messages = max_context_messages
        self.messages: List[Dict[str, Any]] = []
        self.tool_definitions = self._get_all_tools()
        self.tool_functions = self._get_tool_function_map()

    def _get_all_tools(self) -> List[Dict[str, Any]]:
        """
        Get all available tool definitions.

        Returns:
            List of tool definitions
        """
        tools = []
        tools.extend(get_file_tools())
        tools.extend(get_bash_tool())
        tools.extend(get_git_tools())
        return tools

    def _get_tool_function_map(self) -> Dict[str, callable]:
        """
        Get mapping of tool names to functions.

        Returns:
            Dictionary mapping tool names to functions
        """
        tool_map = {}
        tool_map.update(FILE_TOOLS)
        tool_map.update(BASH_TOOLS)
        tool_map.update(GIT_TOOLS)
        return tool_map

    def add_user_message(self, content: str) -> None:
        """
        Add a user message to the conversation.

        Args:
            content: User message content
        """
        self.messages.append({
            "role": "user",
            "content": content
        })
        self._trim_context()

    def add_assistant_message(self, content: str) -> None:
        """
        Add an assistant message to the conversation.

        Args:
            content: Assistant message content
        """
        self.messages.append({
            "role": "assistant",
            "content": content
        })
        self._trim_context()

    def _trim_context(self) -> None:
        """Trim conversation context to max_context_messages."""
        if len(self.messages) > self.max_context_messages:
            # Keep the most recent messages
            self.messages = self.messages[-self.max_context_messages:]

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """
        Execute a tool and return the result.

        Args:
            tool_name: Name of the tool to execute
            arguments: Arguments to pass to the tool

        Returns:
            Tool execution result as string
        """
        try:
            if tool_name not in self.tool_functions:
                return f"Error: Unknown tool '{tool_name}'"

            tool_func = self.tool_functions[tool_name]
            result = tool_func(**arguments)

            return str(result)

        except TypeError as e:
            logger.error(f"Invalid arguments for tool {tool_name}: {e}")
            return f"Error: Invalid arguments for {tool_name}: {str(e)}"
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return f"Error executing {tool_name}: {str(e)}"

    def generate_response(self, user_input: str, max_iterations: int = 5) -> str:
        """
        Generate a response to user input, handling tool calls iteratively.

        Args:
            user_input: User's input message
            max_iterations: Maximum number of tool call iterations

        Returns:
            Final assistant response
        """
        # Add user message
        self.add_user_message(user_input)

        # Prepare messages for model
        model_messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.messages

        iteration = 0
        final_response = ""

        while iteration < max_iterations:
            iteration += 1

            # Generate response from model
            try:
                if self.model.supports_tools():
                    response = self.model.generate(
                        messages=model_messages,
                        tools=self.tool_definitions
                    )
                else:
                    response = self.model.generate(messages=model_messages)

            except Exception as e:
                logger.error(f"Error generating response: {e}")
                return f"Error: Failed to generate response - {str(e)}"

            # Extract content and tool calls
            content = response.get("content", "")
            tool_calls = response.get("tool_calls", [])

            # If there's content, accumulate it
            if content:
                final_response = content

            # If no tool calls, we're done
            if not tool_calls:
                break

            # Execute tool calls
            tool_results = []
            for tool_call in tool_calls:
                tool_name = tool_call.get("name")
                tool_args = tool_call.get("arguments", {})

                logger.info(f"Executing tool: {tool_name} with args: {tool_args}")

                result = self.execute_tool(tool_name, tool_args)
                tool_results.append({
                    "tool_name": tool_name,
                    "result": result
                })

            # Add assistant message with tool calls to context
            self.messages.append({
                "role": "assistant",
                "content": content if content else "[Tool calls made]"
            })

            # Add tool results as user messages (this varies by model)
            tool_result_message = "Tool execution results:\n\n"
            for tool_result in tool_results:
                tool_result_message += f"{tool_result['tool_name']}:\n{tool_result['result']}\n\n"

            self.messages.append({
                "role": "user",
                "content": tool_result_message
            })

            # Update model messages for next iteration
            model_messages = [
                {"role": "system", "content": self.system_prompt}
            ] + self.messages

        # Add final response to conversation
        if final_response:
            # Only add if it's different from the last message
            if not self.messages or self.messages[-1]["content"] != final_response:
                self.add_assistant_message(final_response)

        return final_response if final_response else "I apologize, but I couldn't generate a response."

    def clear_history(self) -> None:
        """Clear conversation history."""
        self.messages = []
        logger.info("Conversation history cleared")

    def get_message_count(self) -> int:
        """
        Get the number of messages in conversation.

        Returns:
            Number of messages
        """
        return len(self.messages)

    def get_context_summary(self) -> str:
        """
        Get a summary of the conversation context.

        Returns:
            Summary string
        """
        msg_count = len(self.messages)
        user_msgs = sum(1 for m in self.messages if m["role"] == "user")
        assistant_msgs = sum(1 for m in self.messages if m["role"] == "assistant")

        return f"Total messages: {msg_count} (User: {user_msgs}, Assistant: {assistant_msgs})"
