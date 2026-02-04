# FlexCode Project Structure

Complete overview of the FlexCode project architecture and file organization.

## Directory Tree

```
/home/ralf/flexcode/
├── flexcode/                    # Main package directory
│   ├── __init__.py             # Package initialization
│   ├── main.py                 # Entry point with CLI argument parsing
│   ├── cli.py                  # Interactive CLI interface
│   │
│   ├── models/                 # Model implementations
│   │   ├── __init__.py        # Model package exports
│   │   ├── base.py            # Abstract base model class
│   │   ├── claude.py          # Anthropic Claude implementation
│   │   ├── deepseek.py        # DeepSeek implementation
│   │   └── ollama_model.py    # Ollama local model implementation
│   │
│   ├── tools/                  # Tool implementations
│   │   ├── __init__.py        # Tool package exports
│   │   ├── files.py           # File operation tools
│   │   ├── bash.py            # Bash command execution
│   │   └── git.py             # Git operation tools
│   │
│   └── core/                   # Core functionality
│       ├── __init__.py        # Core package exports
│       ├── config.py          # Configuration management
│       └── conversation.py    # Conversation manager with tool execution
│
├── config.yaml.example         # Example configuration file
├── requirements.txt            # Python dependencies
├── setup.py                    # Package setup script
├── README.md                   # Comprehensive documentation
├── QUICKSTART.md              # Quick start guide
├── PROJECT_STRUCTURE.md       # This file
├── LICENSE                     # MIT License
├── .gitignore                 # Git ignore rules
├── run.sh                     # Quick start script
└── test_installation.py       # Installation verification script
```

## Component Details

### Core Components

#### `flexcode/main.py`
- Entry point for the application
- Command-line argument parsing
- Environment variable handling
- Initialization and startup

**Key Functions:**
- `main()` - Parse arguments and start CLI

#### `flexcode/cli.py`
- Interactive CLI interface
- Rich formatting and display
- Command processing
- User interaction loop

**Key Classes:**
- `FlexCodeCLI` - Main CLI interface class

**Key Methods:**
- `run()` - Main interaction loop
- `_process_command()` - Handle special commands
- `_initialize_model()` - Setup model and conversation
- `_switch_model()` - Switch between models

### Model Layer

#### `flexcode/models/base.py`
Abstract base class defining the model interface.

**Key Classes:**
- `BaseModel` - Abstract base for all models

**Required Methods:**
- `generate()` - Generate model response
- `supports_tools()` - Check tool support
- `get_model_name()` - Get model identifier

#### `flexcode/models/claude.py`
Claude (Anthropic) implementation.

**Key Classes:**
- `ClaudeModel` - Claude API integration

**Features:**
- Anthropic API client
- Tool/function calling support
- Message formatting
- Error handling

#### `flexcode/models/deepseek.py`
DeepSeek implementation using OpenAI-compatible API.

**Key Classes:**
- `DeepSeekModel` - DeepSeek API integration

**Features:**
- OpenAI-compatible client
- Tool/function calling support
- Custom base URL support
- Error handling

#### `flexcode/models/ollama_model.py`
Ollama local model implementation.

**Key Classes:**
- `OllamaModel` - Ollama integration

**Features:**
- Local model support
- Ollama client
- Limited tool support (model-dependent)
- Connection management

### Tool System

#### `flexcode/tools/files.py`
File operation tools.

**Functions:**
- `read_file()` - Read file contents
- `write_file()` - Write to file
- `edit_file()` - Edit file by replacing text
- `search_files()` - Search for files by pattern
- `glob_files()` - Find files with glob patterns
- `get_file_tools()` - Get tool definitions

**Features:**
- Path validation
- Error handling
- Unicode support
- Permission checks

#### `flexcode/tools/bash.py`
Bash command execution tool.

**Functions:**
- `execute_bash()` - Execute shell commands
- `get_bash_tool()` - Get tool definition

**Features:**
- Timeout protection
- Dangerous command blocking
- Working directory support
- STDOUT/STDERR capture

#### `flexcode/tools/git.py`
Git operation tools.

**Functions:**
- `git_status()` - Repository status
- `git_diff()` - Show changes
- `git_add()` - Stage files
- `git_commit()` - Commit changes
- `git_log()` - Show history
- `get_git_tools()` - Get tool definitions

**Features:**
- Full git workflow support
- Timeout protection
- Error handling
- Repository path support

### Core Functionality

#### `flexcode/core/config.py`
Configuration management system.

**Key Classes:**
- `Config` - Configuration manager

**Key Methods:**
- `_load_config()` - Load from file
- `_override_with_env()` - Environment variable override
- `get_model_config()` - Get model configuration
- `save_config()` - Save configuration
- `create_example_config()` - Create example file

**Features:**
- YAML configuration
- Environment variable support
- Default configuration
- Multi-location config search
- Deep merge for configuration

#### `flexcode/core/conversation.py`
Conversation management with tool execution.

**Key Classes:**
- `ConversationManager` - Manages conversation state

**Key Methods:**
- `generate_response()` - Generate model response with tool calls
- `execute_tool()` - Execute a tool and return result
- `add_user_message()` - Add user message to history
- `clear_history()` - Clear conversation

**Features:**
- Message history management
- Context trimming
- Tool execution
- Multi-turn conversations
- Iterative tool calling

## Data Flow

### 1. Initialization Flow

```
main.py
  └─> Parse CLI arguments
  └─> Load Config
  └─> Initialize FlexCodeCLI
      └─> Setup logging
      └─> Initialize model
      └─> Create ConversationManager
      └─> Setup prompt session
```

### 2. Message Flow

```
User Input
  └─> CLI (cli.py)
      └─> Check if command (/help, /model, etc.)
          └─> Process command
      └─> If regular message
          └─> ConversationManager.generate_response()
              └─> Add to message history
              └─> Call Model.generate()
                  └─> Check for tool calls
                      └─> Execute tools
                      └─> Add results to conversation
                      └─> Call Model.generate() again (if needed)
              └─> Return final response
          └─> Display response to user
```

### 3. Tool Execution Flow

```
Tool Call Detected
  └─> ConversationManager.execute_tool()
      └─> Validate tool name
      └─> Get tool function from mapping
      └─> Execute with arguments
      └─> Catch and format errors
      └─> Return result string
  └─> Add result to conversation
  └─> Continue generation
```

## Configuration System

### Configuration Precedence

1. Command-line arguments (`--model`, `--config`)
2. Environment variables (`ANTHROPIC_API_KEY`, etc.)
3. Configuration file (`config.yaml`)
4. Default built-in configuration

### Configuration Locations

1. Specified via `--config` argument
2. `./config.yaml` (current directory)
3. `~/.flexcode/config.yaml` (home directory)
4. Built-in defaults

## Extension Points

### Adding New Models

1. Create new file in `flexcode/models/`
2. Inherit from `BaseModel`
3. Implement required methods:
   - `generate()`
   - `supports_tools()`
   - `get_model_name()`
4. Add to model initialization in `cli.py`
5. Add configuration section in `config.py`

### Adding New Tools

1. Create tool function in appropriate module
2. Define tool schema (name, description, parameters)
3. Add to tool definitions list
4. Add to tool function mapping
5. Test with conversation manager

### Customizing System Prompt

Edit `config.yaml`:

```yaml
conversation:
  system_prompt: "Your custom prompt here"
```

## Security Considerations

### Bash Command Execution

- Dangerous commands are blocked
- Timeouts prevent infinite loops
- No shell expansion of user input in paths
- Working directory validation

### File Operations

- Path validation and resolution
- Permission error handling
- Binary file detection
- Size limits on operations

### API Keys

- Stored in config file (user responsibility)
- Environment variable support
- Never logged or displayed
- Not included in version control (.gitignore)

## Error Handling

### Levels

1. **User Errors** - Clear messages to user
2. **Tool Errors** - Returned as strings to model
3. **Model Errors** - Caught and displayed to user
4. **Fatal Errors** - Log and exit gracefully

### Logging

- Configurable log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Optional file logging
- Module-level loggers
- Structured log messages

## Testing

### Test Script

`test_installation.py` verifies:
- All dependencies installed
- All modules importable
- File structure complete

Run with:
```bash
python test_installation.py
```

## Performance Considerations

### Context Management

- Configurable message limit
- Automatic context trimming
- Most recent messages kept

### Tool Execution

- Timeout protection
- Lazy loading of tools
- Efficient file operations

### Model Switching

- Models initialized on demand
- Configuration cached
- Fast model switching

## Future Enhancements

Potential areas for expansion:

1. **Streaming Responses** - Real-time token streaming
2. **More Models** - Gemini, GPT-4, etc.
3. **Custom Tools** - Plugin system for user tools
4. **Web Interface** - Optional web UI
5. **Multi-file Operations** - Batch file operations
6. **Code Analysis** - AST-based code tools
7. **Database Tools** - SQL execution and querying
8. **API Integration** - REST API tools
9. **Testing Tools** - Automated test generation
10. **Documentation Tools** - Auto-generate docs

## Maintenance

### Updating Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Running Tests

```bash
python test_installation.py
```

### Cleaning Cache

```bash
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

## Contributing

When contributing:

1. Follow existing code style
2. Add docstrings to all functions
3. Handle errors gracefully
4. Update documentation
5. Test thoroughly
6. Update test_installation.py if adding dependencies

## Support

For issues or questions:

1. Check this documentation
2. Review README.md
3. Check QUICKSTART.md
4. Review logs with DEBUG level
5. Create GitHub issue (if applicable)
