"""Bash command execution tool with timeout and error handling."""

import subprocess
import logging
import shlex
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def execute_bash(command: str, timeout: int = 30, working_dir: str = None) -> str:
    """
    Execute a bash command with timeout.

    Args:
        command: The bash command to execute
        timeout: Timeout in seconds (default: 30)
        working_dir: Working directory for command execution

    Returns:
        Command output or error message
    """
    try:
        # Security check - prevent dangerous commands
        dangerous_patterns = [
            "rm -rf /",
            ":(){ :|:& };:",  # Fork bomb
            "mkfs",
            "dd if=/dev/zero",
            "> /dev/sda"
        ]

        for pattern in dangerous_patterns:
            if pattern in command:
                return f"Error: Potentially dangerous command blocked: '{pattern}'"

        # Execute command
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=working_dir
        )

        # Format output
        output = ""
        if result.stdout:
            output += result.stdout

        if result.stderr:
            if output:
                output += "\n--- STDERR ---\n"
            output += result.stderr

        if result.returncode != 0:
            output += f"\n--- EXIT CODE: {result.returncode} ---"

        return output if output else "Command executed successfully (no output)"

    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout} seconds"
    except FileNotFoundError:
        return "Error: Command not found or working directory does not exist"
    except PermissionError:
        return "Error: Permission denied executing command"
    except Exception as e:
        logger.error(f"Error executing bash command: {e}")
        return f"Error executing command: {str(e)}"


def get_bash_tool() -> List[Dict[str, Any]]:
    """
    Get bash execution tool definition.

    Returns:
        List containing the bash tool definition
    """
    return [
        {
            "name": "execute_bash",
            "description": "Execute a bash command with optional timeout and working directory. Use this to run shell commands, scripts, and system operations.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The bash command to execute"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds (default: 30)",
                        "default": 30
                    },
                    "working_dir": {
                        "type": "string",
                        "description": "Working directory for command execution"
                    }
                },
                "required": ["command"]
            }
        }
    ]


# Tool execution mapping
TOOL_FUNCTIONS = {
    "execute_bash": execute_bash
}
