# FlexCode

A production-ready, multi-model CLI coding assistant that supports Claude (Anthropic), DeepSeek, and Ollama models. FlexCode provides a rich interactive interface with comprehensive file operations, bash command execution, and git integration.

## Features

- **Multi-Model Support**: Switch between Claude, DeepSeek, and Ollama models seamlessly
- **Tool/Function Calling**: Automatic execution of file operations, bash commands, and git operations
- **File Operations**: Read, write, edit, search, and glob files
- **Bash Execution**: Run shell commands with timeout and error handling
- **Git Integration**: Full git workflow support (status, diff, add, commit, log)
- **Rich CLI Interface**: Syntax highlighting, markdown rendering, and interactive prompts
- **Context Management**: Multi-turn conversations with configurable context limits
- **Configuration Management**: YAML-based configuration with environment variable support
- **Persistent History**: Command history across sessions
- **Production-Ready**: Comprehensive error handling, logging, and security checks

## Installation

### Prerequisites

- Python 3.8 or higher
- Git (for git operations)
- Ollama (optional, for local models)

### Setup

1. Clone or download FlexCode:

```bash
cd /home/ralf/flexcode
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install anthropic openai ollama rich pyyaml prompt-toolkit
```

4. Create configuration file:

```bash
python -m flexcode.main --create-config
cp config.yaml.example config.yaml
```

5. Edit `config.yaml` and add your API keys:

```yaml
models:
  claude:
    api_key: your-anthropic-api-key-here

  deepseek:
    api_key: your-deepseek-api-key-here
```

## Usage

### Starting FlexCode

```bash
# Use default configuration
python -m flexcode.main

# Use specific config file
python -m flexcode.main --config /path/to/config.yaml

# Start with specific model
python -m flexcode.main --model deepseek
```

### Environment Variables

You can also set API keys via environment variables:

```bash
export ANTHROPIC_API_KEY="your-key"
export DEEPSEEK_API_KEY="your-key"
export FLEXCODE_MODEL="claude"

python -m flexcode.main
```

### CLI Commands

Once inside FlexCode, you can use these commands:

#### Chat Commands
- Simply type your message to interact with the assistant
- The assistant has access to all tools and can execute them automatically

#### Special Commands

- `/help` - Show help message with all available commands
- `/model <name>` - Switch between models (claude, deepseek, ollama)
- `/models` - List all available models and their status
- `/clear` - Clear conversation history
- `/status` - Show current model and conversation status
- `/exit` or `/quit` - Exit FlexCode

### Available Tools

The assistant can automatically use these tools:

#### File Operations

```python
# Read a file
"Can you read the contents of main.py?"

# Write to a file
"Create a new file called hello.py with a hello world program"

# Edit a file
"In config.yaml, replace 'debug: false' with 'debug: true'"

# Search for files
"Find all Python files in the project"

# Search file contents
"Search for files containing 'TODO' in the src directory"
```

#### Bash Commands

```python
# Run commands
"Run pytest to test the project"
"What's the current git status?"
"List all files in the current directory"
```

#### Git Operations

```python
# Git workflow
"Show me the git status"
"What changes have I made? (git diff)"
"Stage all Python files"
"Commit the changes with message 'Add new feature'"
"Show the last 5 commits"
```

## Architecture

### Project Structure

```
flexcode/
├── flexcode/
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── cli.py               # CLI interface
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py          # Abstract base model
│   │   ├── claude.py        # Claude implementation
│   │   ├── deepseek.py      # DeepSeek implementation
│   │   └── ollama_model.py  # Ollama implementation
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── files.py         # File operation tools
│   │   ├── bash.py          # Bash execution tool
│   │   └── git.py           # Git operation tools
│   └── core/
│       ├── __init__.py
│       ├── config.py        # Configuration management
│       └── conversation.py  # Conversation manager
├── config.yaml.example      # Example configuration
└── README.md               # This file
```

### Design Patterns

#### Abstract Model Interface

All models implement the `BaseModel` abstract class:

```python
class BaseModel(ABC):
    @abstractmethod
    def generate(self, messages, tools=None, stream=False, **kwargs):
        """Generate a response from the model."""
        pass

    @abstractmethod
    def supports_tools(self) -> bool:
        """Check if model supports tool calling."""
        pass
```

This allows seamless switching between different model providers.

#### Tool System

Tools follow a consistent interface:

1. Tool definitions describe the tool's purpose and parameters
2. Tool functions implement the actual functionality
3. The conversation manager handles tool execution and result formatting

#### Conversation Management

The `ConversationManager` handles:
- Message history and context trimming
- Tool call detection and execution
- Multi-turn conversations with tool results
- Iterative tool calling until completion

## Configuration

### Configuration File Format

```yaml
# Default model
default_model: claude

# Model configurations
models:
  claude:
    api_key: sk-ant-...
    model: claude-3-5-sonnet-20241022
    max_tokens: 4096

  deepseek:
    api_key: sk-...
    model: deepseek-chat
    base_url: https://api.deepseek.com
    max_tokens: 4096

  ollama:
    model: llama3.1
    host: http://localhost:11434
    max_tokens: 4096

# Conversation settings
conversation:
  max_context_messages: 20
  system_prompt: "You are a helpful coding assistant..."

# Logging
logging:
  level: INFO
  file: /path/to/logfile.log  # Optional
```

### Configuration Locations

FlexCode searches for configuration files in this order:

1. Path specified via `--config` argument
2. `config.yaml` in current directory
3. `~/.flexcode/config.yaml` in home directory
4. Built-in defaults if no config file found

## Security

FlexCode includes several security features:

- **Command Filtering**: Dangerous bash commands are blocked (e.g., `rm -rf /`, fork bombs)
- **Timeout Protection**: All bash commands have configurable timeouts (default: 30s)
- **Path Validation**: File operations validate and resolve paths
- **API Key Management**: API keys can be stored in config file or environment variables

## Error Handling

- Comprehensive error handling throughout the codebase
- Clear error messages for users
- Detailed logging for debugging
- Graceful degradation when tools fail

## Logging

Configure logging in `config.yaml`:

```yaml
logging:
  level: INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
  file: flexcode.log  # Optional log file
```

Logs include:
- Model initialization and switching
- Tool executions and results
- API errors and exceptions
- Configuration loading

## Examples

### Example Session

```
Welcome to FlexCode!
Current Model: Claude (claude-3-5-sonnet-20241022)
Type /help for commands or start chatting!

> Create a Python script that prints hello world

Thinking...
Assistant: I'll create a simple Python script for you.

[Tool: write_file]
Successfully wrote 44 characters to 'hello.py'

I've created hello.py with a simple hello world program. Would you like me to run it?

> Yes, run it

Thinking...
Assistant: [Tool: execute_bash]
Output: Hello, World!

The script executed successfully and printed "Hello, World!"

> /model deepseek

Switched to DeepSeek (deepseek-chat)

> /status

┌─────────────── FlexCode Status ───────────────┐
│ Current Model: DeepSeek (deepseek-chat)       │
│ Tool Support: Yes                              │
│ Conversation: Total messages: 6                │
│              (User: 3, Assistant: 3)           │
└────────────────────────────────────────────────┘

> /exit

Goodbye!
```

### File Operations Example

```bash
> Read the requirements.txt file and tell me what dependencies we have

[Tool: read_file - requirements.txt]
The project has the following dependencies:
- anthropic>=0.77.1 - For Claude API
- openai>=2.16.0 - For DeepSeek (OpenAI-compatible API)
- ollama>=0.6.1 - For local Ollama models
- rich>=14.3.2 - For rich CLI formatting
- pyyaml>=6.0 - For config file parsing
- prompt-toolkit>=3.0.52 - For interactive prompts
```

### Git Workflow Example

```bash
> Show me what files have changed

[Tool: git_status]
On branch main
Changes not staged for commit:
  modified:   flexcode/cli.py
  modified:   flexcode/models/claude.py

Untracked files:
  flexcode/tools/new_tool.py

> Stage all the modified files and commit them

[Tool: git_add - flexcode/cli.py flexcode/models/claude.py]
Successfully staged files

[Tool: git_commit]
Committed changes with message: "Update CLI and Claude model implementation"
```

## Troubleshooting

### API Key Issues

If you get authentication errors:

1. Check that your API keys are correctly set in `config.yaml` or environment variables
2. Verify the API key format is correct
3. Ensure you have credits/quota available with your provider

### Ollama Connection Issues

If Ollama fails to connect:

1. Ensure Ollama is installed and running: `ollama serve`
2. Check the host configuration in `config.yaml`
3. Verify the model is pulled: `ollama pull llama3.1`

### Tool Execution Errors

If tool execution fails:

1. Check file permissions for file operations
2. Verify working directory exists for bash commands
3. Ensure git repository is initialized for git operations

## Advanced Usage

### Custom System Prompt

Modify the system prompt in `config.yaml` to customize assistant behavior:

```yaml
conversation:
  system_prompt: "You are an expert Python developer specializing in data science. When writing code, prefer pandas and numpy."
```

### Timeout Configuration

Adjust bash command timeouts:

```python
> Run this long-running command with a 60 second timeout

[Tool: execute_bash with timeout=60]
```

### Context Management

Adjust conversation context limits:

```yaml
conversation:
  max_context_messages: 50  # Keep more history
```

## Contributing

FlexCode is designed to be extensible:

### Adding New Models

1. Create a new model class in `flexcode/models/`
2. Inherit from `BaseModel`
3. Implement `generate()` and `supports_tools()` methods
4. Add configuration to `config.yaml`

### Adding New Tools

1. Create tool functions in appropriate module
2. Define tool schema with input parameters
3. Add to tool definitions list
4. Update tool function mapping

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or contributions:
- Create an issue on GitHub
- Review the documentation
- Check logs for detailed error information

## Changelog

### Version 1.0.0

- Initial release
- Support for Claude, DeepSeek, and Ollama
- File operations (read, write, edit, search, glob)
- Bash command execution
- Git operations
- Rich CLI interface
- Configuration management
- Multi-turn conversations
- Tool/function calling