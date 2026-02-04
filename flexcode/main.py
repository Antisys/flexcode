"""Main entry point for FlexCode."""

import argparse
import sys
from pathlib import Path
from .cli import main as cli_main
from .core.config import Config


def main():
    """Main entry point with command-line argument parsing."""
    parser = argparse.ArgumentParser(
        description="FlexCode - Multi-model CLI coding assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  flexcode                          # Start with default config
  flexcode --config my_config.yaml  # Use specific config file
  flexcode --create-config          # Create example config file
  flexcode --model deepseek         # Start with specific model

Environment Variables:
  ANTHROPIC_API_KEY    - API key for Claude
  DEEPSEEK_API_KEY     - API key for DeepSeek
  FLEXCODE_MODEL       - Default model to use
        """
    )

    parser.add_argument(
        "--config",
        "-c",
        help="Path to configuration file",
        type=str,
        default=None
    )

    parser.add_argument(
        "--model",
        "-m",
        help="Model to use (claude, deepseek, ollama)",
        type=str,
        choices=["claude", "deepseek", "ollama"],
        default=None
    )

    parser.add_argument(
        "--create-config",
        help="Create an example configuration file and exit",
        action="store_true"
    )

    parser.add_argument(
        "--version",
        "-v",
        help="Show version and exit",
        action="store_true"
    )

    args = parser.parse_args()

    # Handle version
    if args.version:
        from . import __version__
        print(f"FlexCode version {__version__}")
        sys.exit(0)

    # Handle config creation
    if args.create_config:
        output_path = "config.yaml.example"
        try:
            Config.create_example_config(output_path)
            print(f"Example configuration created at: {output_path}")
            print("Copy this to config.yaml and fill in your API keys.")
            sys.exit(0)
        except Exception as e:
            print(f"Error creating config file: {e}", file=sys.stderr)
            sys.exit(1)

    # Set default model via environment if specified
    if args.model:
        import os
        os.environ["FLEXCODE_MODEL"] = args.model

    # Start CLI
    try:
        cli_main(config_path=args.config)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
