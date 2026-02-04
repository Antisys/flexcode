"""CLI interface for FlexCode with rich formatting and interactive features."""

import logging
import sys
from typing import Optional
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from rich.syntax import Syntax
from rich.table import Table
from rich import box
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

from .core.config import Config
from .core.conversation import ConversationManager
from .models.claude import ClaudeModel
from .models.deepseek import DeepSeekModel
from .models.ollama_model import OllamaModel

logger = logging.getLogger(__name__)


class FlexCodeCLI:
    """Main CLI interface for FlexCode."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize FlexCode CLI.

        Args:
            config_path: Optional path to configuration file
        """
        self.console = Console()
        self.config = Config(config_path)
        self.current_model_name = self.config.get_default_model()
        self.model = None
        self.conversation = None

        # Setup logging
        self._setup_logging()

        # Initialize model
        self._initialize_model()

        # Setup prompt session with history
        history_file = Path.home() / ".flexcode" / "history.txt"
        history_file.parent.mkdir(parents=True, exist_ok=True)
        self.prompt_session = PromptSession(history=FileHistory(str(history_file)))

    def _setup_logging(self) -> None:
        """Configure logging based on config."""
        log_config = self.config.get_logging_config()
        level = getattr(logging, log_config.get("level", "INFO"))

        handlers = [logging.StreamHandler()]

        if log_config.get("file"):
            handlers.append(logging.FileHandler(log_config["file"]))

        logging.basicConfig(
            level=level,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=handlers
        )

    def _initialize_model(self) -> None:
        """Initialize the current model and conversation manager."""
        try:
            model_config = self.config.get_model_config(self.current_model_name)

            if self.current_model_name == "claude":
                self.model = ClaudeModel(model_config)
            elif self.current_model_name == "deepseek":
                self.model = DeepSeekModel(model_config)
            elif self.current_model_name == "ollama":
                self.model = OllamaModel(model_config)
            else:
                raise ValueError(f"Unknown model: {self.current_model_name}")

            # Initialize conversation manager
            conv_config = self.config.get_conversation_config()
            self.conversation = ConversationManager(
                model=self.model,
                system_prompt=conv_config["system_prompt"],
                max_context_messages=conv_config["max_context_messages"]
            )

            logger.info(f"Initialized model: {self.model.get_model_name()}")

        except Exception as e:
            self.console.print(f"[bold red]Error initializing model:[/bold red] {str(e)}")
            logger.error(f"Failed to initialize model: {e}")
            sys.exit(1)

    def _switch_model(self, model_name: str) -> None:
        """
        Switch to a different model.

        Args:
            model_name: Name of the model to switch to
        """
        if model_name not in ["claude", "deepseek", "ollama"]:
            self.console.print(f"[yellow]Unknown model: {model_name}[/yellow]")
            self.console.print("Available models: claude, deepseek, ollama")
            return

        self.current_model_name = model_name
        self._initialize_model()
        self.console.print(f"[green]Switched to {self.model.get_model_name()}[/green]")

    def _show_help(self) -> None:
        """Display help information."""
        help_text = """
# FlexCode Commands

## Chat Commands
- Type your message to chat with the assistant
- The assistant has access to file operations, bash commands, and git tools

## Special Commands
- `/help` - Show this help message
- `/model <name>` - Switch model (claude, deepseek, ollama)
- `/models` - List available models
- `/clear` - Clear conversation history
- `/status` - Show current status and context
- `/exit` or `/quit` - Exit FlexCode

## Available Tools
The assistant can use these tools automatically:

**File Operations:**
- read_file - Read file contents
- write_file - Write to a file
- edit_file - Edit file by replacing text
- search_files - Search for files by pattern
- glob_files - Find files with glob patterns

**Bash Execution:**
- execute_bash - Run shell commands

**Git Operations:**
- git_status - Get repository status
- git_diff - Show changes
- git_add - Stage files
- git_commit - Commit changes
- git_log - Show commit history
"""
        self.console.print(Markdown(help_text))

    def _show_models(self) -> None:
        """Display available models."""
        table = Table(title="Available Models", box=box.ROUNDED)
        table.add_column("Model", style="cyan", no_wrap=True)
        table.add_column("Status", style="green")
        table.add_column("Current", style="yellow")

        models = ["claude", "deepseek", "ollama"]
        for model in models:
            try:
                config = self.config.get_model_config(model)
                status = "Configured"
                if model == "claude" or model == "deepseek":
                    if not config.get("api_key"):
                        status = "Missing API Key"
            except:
                status = "Not Configured"

            current = "✓" if model == self.current_model_name else ""
            table.add_row(model, status, current)

        self.console.print(table)

    def _show_status(self) -> None:
        """Display current status."""
        status_panel = f"""
**Current Model:** {self.model.get_model_name()}
**Tool Support:** {"Yes" if self.model.supports_tools() else "No"}
**Conversation:** {self.conversation.get_context_summary()}
"""
        self.console.print(Panel(
            Markdown(status_panel),
            title="FlexCode Status",
            border_style="blue"
        ))

    def _process_command(self, user_input: str) -> bool:
        """
        Process special commands.

        Args:
            user_input: User input string

        Returns:
            True if should continue, False if should exit
        """
        command = user_input.strip().lower()

        if command in ["/exit", "/quit"]:
            return False

        elif command == "/help":
            self._show_help()

        elif command == "/models":
            self._show_models()

        elif command.startswith("/model "):
            model_name = command.split(" ", 1)[1].strip()
            self._switch_model(model_name)

        elif command == "/clear":
            self.conversation.clear_history()
            self.console.print("[green]Conversation history cleared[/green]")

        elif command == "/status":
            self._show_status()

        else:
            self.console.print(f"[yellow]Unknown command: {command}[/yellow]")
            self.console.print("Type /help for available commands")

        return True

    def _display_response(self, response: str) -> None:
        """
        Display assistant response with formatting.

        Args:
            response: Response text to display
        """
        # Check if response contains code blocks
        if "```" in response:
            self.console.print(Markdown(response))
        else:
            self.console.print(f"[bold cyan]Assistant:[/bold cyan] {response}")

    def run(self) -> None:
        """Run the main CLI loop."""
        # Display welcome message
        welcome = Panel.fit(
            f"[bold cyan]Welcome to FlexCode![/bold cyan]\n"
            f"Current Model: {self.model.get_model_name()}\n"
            f"Type /help for commands or start chatting!",
            border_style="green"
        )
        self.console.print(welcome)

        # Main loop
        while True:
            try:
                # Get user input
                user_input = self.prompt_session.prompt("\n> ").strip()

                if not user_input:
                    continue

                # Check for commands
                if user_input.startswith("/"):
                    if not self._process_command(user_input):
                        break
                    continue

                # Generate response
                self.console.print("[dim]Thinking...[/dim]")

                try:
                    response = self.conversation.generate_response(user_input)
                    self._display_response(response)

                except Exception as e:
                    self.console.print(f"[bold red]Error:[/bold red] {str(e)}")
                    logger.error(f"Error generating response: {e}")

            except KeyboardInterrupt:
                self.console.print("\n[yellow]Use /exit to quit[/yellow]")
                continue

            except EOFError:
                break

        # Exit message
        self.console.print("\n[bold cyan]Goodbye![/bold cyan]")


def main(config_path: Optional[str] = None):
    """
    Main entry point for FlexCode CLI.

    Args:
        config_path: Optional path to configuration file
    """
    try:
        cli = FlexCodeCLI(config_path)
        cli.run()
    except Exception as e:
        console = Console()
        console.print(f"[bold red]Fatal error:[/bold red] {str(e)}")
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
