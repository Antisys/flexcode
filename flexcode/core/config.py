"""Configuration management for FlexCode."""

import os
import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class Config:
    """Manages FlexCode configuration from file and environment variables."""

    DEFAULT_CONFIG = {
        "default_model": "claude",
        "models": {
            "claude": {
                "api_key": None,
                "model": "claude-3-5-sonnet-20241022",
                "max_tokens": 4096
            },
            "deepseek": {
                "api_key": None,
                "model": "deepseek-chat",
                "base_url": "https://api.deepseek.com",
                "max_tokens": 4096
            },
            "ollama": {
                "model": "llama3.1",
                "host": "http://localhost:11434",
                "max_tokens": 4096
            }
        },
        "conversation": {
            "max_context_messages": 20,
            "system_prompt": "You are a helpful coding assistant with access to file operations, bash commands, and git tools. Help users with their coding tasks efficiently and accurately."
        },
        "logging": {
            "level": "INFO",
            "file": None
        }
    }

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration.

        Args:
            config_path: Optional path to config file. If not provided,
                        looks for config.yaml in current directory or ~/.flexcode/config.yaml
        """
        self.config_path = self._find_config_file(config_path)
        self.config = self._load_config()
        self._override_with_env()

    def _find_config_file(self, config_path: Optional[str]) -> Optional[Path]:
        """
        Find configuration file.

        Args:
            config_path: Explicit path to config file

        Returns:
            Path to config file or None if not found
        """
        if config_path:
            path = Path(config_path).expanduser().resolve()
            if path.exists():
                return path
            logger.warning(f"Specified config file not found: {config_path}")
            return None

        # Check current directory
        local_config = Path("config.yaml")
        if local_config.exists():
            return local_config

        # Check home directory
        home_config = Path.home() / ".flexcode" / "config.yaml"
        if home_config.exists():
            return home_config

        logger.info("No config file found, using defaults")
        return None

    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from file or use defaults.

        Returns:
            Configuration dictionary
        """
        if not self.config_path:
            return self.DEFAULT_CONFIG.copy()

        try:
            with open(self.config_path, 'r') as f:
                user_config = yaml.safe_load(f) or {}

            # Merge with defaults
            config = self.DEFAULT_CONFIG.copy()
            self._deep_merge(config, user_config)

            logger.info(f"Loaded configuration from {self.config_path}")
            return config

        except yaml.YAMLError as e:
            logger.error(f"Error parsing config file: {e}")
            return self.DEFAULT_CONFIG.copy()
        except Exception as e:
            logger.error(f"Error loading config file: {e}")
            return self.DEFAULT_CONFIG.copy()

    def _deep_merge(self, base: Dict, update: Dict) -> None:
        """
        Deep merge update dict into base dict.

        Args:
            base: Base dictionary to merge into
            update: Dictionary with updates
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def _override_with_env(self) -> None:
        """Override configuration with environment variables."""
        # Check for API keys in environment
        if "ANTHROPIC_API_KEY" in os.environ:
            self.config["models"]["claude"]["api_key"] = os.environ["ANTHROPIC_API_KEY"]

        if "DEEPSEEK_API_KEY" in os.environ:
            self.config["models"]["deepseek"]["api_key"] = os.environ["DEEPSEEK_API_KEY"]

        # Check for default model override
        if "FLEXCODE_MODEL" in os.environ:
            self.config["default_model"] = os.environ["FLEXCODE_MODEL"]

    def get_model_config(self, model_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific model.

        Args:
            model_name: Name of the model (claude, deepseek, ollama)

        Returns:
            Model configuration dictionary

        Raises:
            ValueError: If model is not configured
        """
        if model_name not in self.config["models"]:
            raise ValueError(f"Model '{model_name}' is not configured")

        return self.config["models"][model_name].copy()

    def get_default_model(self) -> str:
        """
        Get the default model name.

        Returns:
            Default model name
        """
        return self.config["default_model"]

    def get_conversation_config(self) -> Dict[str, Any]:
        """
        Get conversation configuration.

        Returns:
            Conversation configuration dictionary
        """
        return self.config["conversation"].copy()

    def get_logging_config(self) -> Dict[str, Any]:
        """
        Get logging configuration.

        Returns:
            Logging configuration dictionary
        """
        return self.config["logging"].copy()

    def save_config(self, path: Optional[str] = None) -> None:
        """
        Save current configuration to file.

        Args:
            path: Optional path to save to. If not provided, uses loaded config path
        """
        save_path = Path(path) if path else self.config_path

        if not save_path:
            save_path = Path.home() / ".flexcode" / "config.yaml"
            save_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(save_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)

            logger.info(f"Configuration saved to {save_path}")

        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            raise

    @staticmethod
    def create_example_config(path: str = "config.yaml.example") -> None:
        """
        Create an example configuration file.

        Args:
            path: Path where to create the example config
        """
        example = """# FlexCode Configuration File
# Copy this to config.yaml and fill in your API keys

# Default model to use (claude, deepseek, or ollama)
default_model: claude

# Model configurations
models:
  claude:
    api_key: your-anthropic-api-key-here
    model: claude-3-5-sonnet-20241022
    max_tokens: 4096

  deepseek:
    api_key: your-deepseek-api-key-here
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
  system_prompt: "You are a helpful coding assistant with access to file operations, bash commands, and git tools. Help users with their coding tasks efficiently and accurately."

# Logging configuration
logging:
  level: INFO
  file: null  # Set to a file path to enable file logging
"""

        try:
            with open(path, 'w') as f:
                f.write(example)
            logger.info(f"Example configuration created at {path}")
        except Exception as e:
            logger.error(f"Error creating example config: {e}")
            raise
