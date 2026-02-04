"""Git operation tools for version control."""

import logging
from typing import Dict, Any, List
from pathlib import Path
import subprocess

logger = logging.getLogger(__name__)


def git_status(repo_path: str = ".") -> str:
    """
    Get git repository status.

    Args:
        repo_path: Path to the git repository (default: current directory)

    Returns:
        Git status output
    """
    try:
        result = subprocess.run(
            ["git", "status"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            return f"Error: {result.stderr}"

        return result.stdout

    except subprocess.TimeoutExpired:
        return "Error: Git command timed out"
    except FileNotFoundError:
        return "Error: Git is not installed or repository not found"
    except Exception as e:
        logger.error(f"Error getting git status: {e}")
        return f"Error: {str(e)}"


def git_diff(file_path: str = None, repo_path: str = ".") -> str:
    """
    Show git diff for changes.

    Args:
        file_path: Optional specific file to diff
        repo_path: Path to the git repository (default: current directory)

    Returns:
        Git diff output
    """
    try:
        cmd = ["git", "diff"]
        if file_path:
            cmd.append(file_path)

        result = subprocess.run(
            cmd,
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            return f"Error: {result.stderr}"

        return result.stdout if result.stdout else "No changes to show"

    except subprocess.TimeoutExpired:
        return "Error: Git command timed out"
    except FileNotFoundError:
        return "Error: Git is not installed or repository not found"
    except Exception as e:
        logger.error(f"Error getting git diff: {e}")
        return f"Error: {str(e)}"


def git_add(file_paths: str, repo_path: str = ".") -> str:
    """
    Stage files for commit.

    Args:
        file_paths: File path(s) to stage (can be space-separated)
        repo_path: Path to the git repository (default: current directory)

    Returns:
        Success or error message
    """
    try:
        # Split file paths and add each
        files = file_paths.split()
        cmd = ["git", "add"] + files

        result = subprocess.run(
            cmd,
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            return f"Error: {result.stderr}"

        return f"Successfully staged: {file_paths}"

    except subprocess.TimeoutExpired:
        return "Error: Git command timed out"
    except FileNotFoundError:
        return "Error: Git is not installed or repository not found"
    except Exception as e:
        logger.error(f"Error staging files: {e}")
        return f"Error: {str(e)}"


def git_commit(message: str, repo_path: str = ".") -> str:
    """
    Commit staged changes.

    Args:
        message: Commit message
        repo_path: Path to the git repository (default: current directory)

    Returns:
        Success or error message
    """
    try:
        result = subprocess.run(
            ["git", "commit", "-m", message],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            return f"Error: {result.stderr}"

        return result.stdout

    except subprocess.TimeoutExpired:
        return "Error: Git command timed out"
    except FileNotFoundError:
        return "Error: Git is not installed or repository not found"
    except Exception as e:
        logger.error(f"Error committing changes: {e}")
        return f"Error: {str(e)}"


def git_log(max_count: int = 10, repo_path: str = ".") -> str:
    """
    Show git commit history.

    Args:
        max_count: Maximum number of commits to show (default: 10)
        repo_path: Path to the git repository (default: current directory)

    Returns:
        Git log output
    """
    try:
        result = subprocess.run(
            ["git", "log", f"--max-count={max_count}", "--oneline"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            return f"Error: {result.stderr}"

        return result.stdout if result.stdout else "No commits found"

    except subprocess.TimeoutExpired:
        return "Error: Git command timed out"
    except FileNotFoundError:
        return "Error: Git is not installed or repository not found"
    except Exception as e:
        logger.error(f"Error getting git log: {e}")
        return f"Error: {str(e)}"


def get_git_tools() -> List[Dict[str, Any]]:
    """
    Get git operation tool definitions.

    Returns:
        List of tool definitions for git operations
    """
    return [
        {
            "name": "git_status",
            "description": "Get the status of a git repository, showing modified, staged, and untracked files.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "repo_path": {
                        "type": "string",
                        "description": "Path to the git repository (default: current directory)"
                    }
                },
                "required": []
            }
        },
        {
            "name": "git_diff",
            "description": "Show differences between working directory and last commit, or for a specific file.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Optional specific file to diff"
                    },
                    "repo_path": {
                        "type": "string",
                        "description": "Path to the git repository (default: current directory)"
                    }
                },
                "required": []
            }
        },
        {
            "name": "git_add",
            "description": "Stage files for commit. Can stage multiple files by separating with spaces.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "file_paths": {
                        "type": "string",
                        "description": "File path(s) to stage (can be space-separated)"
                    },
                    "repo_path": {
                        "type": "string",
                        "description": "Path to the git repository (default: current directory)"
                    }
                },
                "required": ["file_paths"]
            }
        },
        {
            "name": "git_commit",
            "description": "Commit staged changes with a message.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "Commit message"
                    },
                    "repo_path": {
                        "type": "string",
                        "description": "Path to the git repository (default: current directory)"
                    }
                },
                "required": ["message"]
            }
        },
        {
            "name": "git_log",
            "description": "Show git commit history with one-line format.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "max_count": {
                        "type": "integer",
                        "description": "Maximum number of commits to show (default: 10)"
                    },
                    "repo_path": {
                        "type": "string",
                        "description": "Path to the git repository (default: current directory)"
                    }
                },
                "required": []
            }
        }
    ]


# Tool execution mapping
TOOL_FUNCTIONS = {
    "git_status": git_status,
    "git_diff": git_diff,
    "git_add": git_add,
    "git_commit": git_commit,
    "git_log": git_log
}
