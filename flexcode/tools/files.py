"""File operation tools for reading, writing, editing, and searching files."""

import os
import glob
import logging
from typing import Dict, Any, List
from pathlib import Path

logger = logging.getLogger(__name__)


def read_file(file_path: str, start_line: int = None, end_line: int = None) -> str:
    """
    Read contents of a file.

    Args:
        file_path: Path to the file to read
        start_line: Optional starting line number (1-indexed)
        end_line: Optional ending line number (1-indexed)

    Returns:
        File contents as string
    """
    try:
        path = Path(file_path).expanduser().resolve()

        if not path.exists():
            return f"Error: File '{file_path}' does not exist"

        if not path.is_file():
            return f"Error: '{file_path}' is not a file"

        with open(path, 'r', encoding='utf-8') as f:
            if start_line is None and end_line is None:
                content = f.read()
            else:
                lines = f.readlines()
                start = (start_line - 1) if start_line else 0
                end = end_line if end_line else len(lines)
                content = ''.join(lines[start:end])

        return content

    except UnicodeDecodeError:
        return f"Error: File '{file_path}' is not a text file (binary content)"
    except PermissionError:
        return f"Error: Permission denied reading '{file_path}'"
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        return f"Error reading file: {str(e)}"


def write_file(file_path: str, content: str) -> str:
    """
    Write content to a file (overwrites existing content).

    Args:
        file_path: Path to the file to write
        content: Content to write to the file

    Returns:
        Success or error message
    """
    try:
        path = Path(file_path).expanduser().resolve()

        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)

        return f"Successfully wrote {len(content)} characters to '{file_path}'"

    except PermissionError:
        return f"Error: Permission denied writing to '{file_path}'"
    except Exception as e:
        logger.error(f"Error writing file {file_path}: {e}")
        return f"Error writing file: {str(e)}"


def edit_file(file_path: str, old_text: str, new_text: str) -> str:
    """
    Edit a file by replacing old_text with new_text.

    Args:
        file_path: Path to the file to edit
        old_text: Text to search for and replace
        new_text: Text to replace with

    Returns:
        Success or error message
    """
    try:
        path = Path(file_path).expanduser().resolve()

        if not path.exists():
            return f"Error: File '{file_path}' does not exist"

        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        if old_text not in content:
            return f"Error: Text to replace not found in '{file_path}'"

        # Count occurrences
        count = content.count(old_text)

        # Replace all occurrences
        new_content = content.replace(old_text, new_text)

        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)

        return f"Successfully replaced {count} occurrence(s) in '{file_path}'"

    except UnicodeDecodeError:
        return f"Error: File '{file_path}' is not a text file"
    except PermissionError:
        return f"Error: Permission denied editing '{file_path}'"
    except Exception as e:
        logger.error(f"Error editing file {file_path}: {e}")
        return f"Error editing file: {str(e)}"


def search_files(pattern: str, content_pattern: str = None, directory: str = ".") -> str:
    """
    Search for files matching a pattern, optionally filtering by content.

    Args:
        pattern: File name pattern (supports glob patterns like *.py)
        content_pattern: Optional text pattern to search within files
        directory: Directory to search in (default: current directory)

    Returns:
        List of matching files or error message
    """
    try:
        dir_path = Path(directory).expanduser().resolve()

        if not dir_path.exists():
            return f"Error: Directory '{directory}' does not exist"

        # Search for files matching pattern
        search_pattern = str(dir_path / "**" / pattern)
        matching_files = glob.glob(search_pattern, recursive=True)

        if not matching_files:
            return f"No files found matching pattern '{pattern}' in '{directory}'"

        # Filter by content if content_pattern is provided
        if content_pattern:
            filtered_files = []
            for file_path in matching_files:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        if content_pattern in f.read():
                            filtered_files.append(file_path)
                except (UnicodeDecodeError, PermissionError):
                    continue

            if not filtered_files:
                return f"No files found containing '{content_pattern}'"

            matching_files = filtered_files

        # Format results
        result = f"Found {len(matching_files)} matching file(s):\n"
        for file_path in sorted(matching_files)[:50]:  # Limit to 50 results
            result += f"  - {file_path}\n"

        if len(matching_files) > 50:
            result += f"  ... and {len(matching_files) - 50} more\n"

        return result

    except Exception as e:
        logger.error(f"Error searching files: {e}")
        return f"Error searching files: {str(e)}"


def glob_files(pattern: str, directory: str = ".") -> str:
    """
    Find files matching a glob pattern.

    Args:
        pattern: Glob pattern (e.g., *.py, src/**/*.js)
        directory: Directory to search in (default: current directory)

    Returns:
        List of matching file paths
    """
    try:
        dir_path = Path(directory).expanduser().resolve()

        if not dir_path.exists():
            return f"Error: Directory '{directory}' does not exist"

        # Handle both absolute and relative patterns
        if Path(pattern).is_absolute():
            search_pattern = pattern
        else:
            search_pattern = str(dir_path / pattern)

        matching_files = glob.glob(search_pattern, recursive=True)

        if not matching_files:
            return f"No files found matching pattern '{pattern}'"

        result = f"Found {len(matching_files)} matching file(s):\n"
        for file_path in sorted(matching_files)[:100]:  # Limit to 100 results
            result += f"  - {file_path}\n"

        if len(matching_files) > 100:
            result += f"  ... and {len(matching_files) - 100} more\n"

        return result

    except Exception as e:
        logger.error(f"Error globbing files: {e}")
        return f"Error globbing files: {str(e)}"


def get_file_tools() -> List[Dict[str, Any]]:
    """
    Get file operation tool definitions.

    Returns:
        List of tool definitions for file operations
    """
    return [
        {
            "name": "read_file",
            "description": "Read the contents of a file. Optionally specify start_line and end_line to read a specific range.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to read"
                    },
                    "start_line": {
                        "type": "integer",
                        "description": "Optional starting line number (1-indexed)"
                    },
                    "end_line": {
                        "type": "integer",
                        "description": "Optional ending line number (1-indexed)"
                    }
                },
                "required": ["file_path"]
            }
        },
        {
            "name": "write_file",
            "description": "Write content to a file. Creates the file if it doesn't exist, overwrites if it does.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to write"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write to the file"
                    }
                },
                "required": ["file_path", "content"]
            }
        },
        {
            "name": "edit_file",
            "description": "Edit a file by replacing old_text with new_text. All occurrences will be replaced.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to edit"
                    },
                    "old_text": {
                        "type": "string",
                        "description": "Text to search for and replace"
                    },
                    "new_text": {
                        "type": "string",
                        "description": "Text to replace with"
                    }
                },
                "required": ["file_path", "old_text", "new_text"]
            }
        },
        {
            "name": "search_files",
            "description": "Search for files matching a pattern, optionally filtering by content.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "File name pattern (supports glob patterns like *.py)"
                    },
                    "content_pattern": {
                        "type": "string",
                        "description": "Optional text pattern to search within files"
                    },
                    "directory": {
                        "type": "string",
                        "description": "Directory to search in (default: current directory)"
                    }
                },
                "required": ["pattern"]
            }
        },
        {
            "name": "glob_files",
            "description": "Find files matching a glob pattern (e.g., *.py, src/**/*.js).",
            "input_schema": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "Glob pattern (e.g., *.py, src/**/*.js)"
                    },
                    "directory": {
                        "type": "string",
                        "description": "Directory to search in (default: current directory)"
                    }
                },
                "required": ["pattern"]
            }
        }
    ]


# Tool execution mapping
TOOL_FUNCTIONS = {
    "read_file": read_file,
    "write_file": write_file,
    "edit_file": edit_file,
    "search_files": search_files,
    "glob_files": glob_files
}
