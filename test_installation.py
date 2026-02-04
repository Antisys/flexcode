"""Test script to verify FlexCode installation."""

import sys
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")

    try:
        import anthropic
        print("  ✓ anthropic")
    except ImportError:
        print("  ✗ anthropic - run: pip install anthropic")
        return False

    try:
        import openai
        print("  ✓ openai")
    except ImportError:
        print("  ✗ openai - run: pip install openai")
        return False

    try:
        import ollama
        print("  ✓ ollama")
    except ImportError:
        print("  ✗ ollama - run: pip install ollama")
        return False

    try:
        import rich
        print("  ✓ rich")
    except ImportError:
        print("  ✗ rich - run: pip install rich")
        return False

    try:
        import yaml
        print("  ✓ pyyaml")
    except ImportError:
        print("  ✗ pyyaml - run: pip install pyyaml")
        return False

    try:
        import prompt_toolkit
        print("  ✓ prompt_toolkit")
    except ImportError:
        print("  ✗ prompt_toolkit - run: pip install prompt-toolkit")
        return False

    return True


def test_flexcode_modules():
    """Test that FlexCode modules can be imported."""
    print("\nTesting FlexCode modules...")

    try:
        from flexcode.models.base import BaseModel
        print("  ✓ flexcode.models.base")
    except ImportError as e:
        print(f"  ✗ flexcode.models.base - {e}")
        return False

    try:
        from flexcode.models.claude import ClaudeModel
        print("  ✓ flexcode.models.claude")
    except ImportError as e:
        print(f"  ✗ flexcode.models.claude - {e}")
        return False

    try:
        from flexcode.models.deepseek import DeepSeekModel
        print("  ✓ flexcode.models.deepseek")
    except ImportError as e:
        print(f"  ✗ flexcode.models.deepseek - {e}")
        return False

    try:
        from flexcode.models.ollama_model import OllamaModel
        print("  ✓ flexcode.models.ollama_model")
    except ImportError as e:
        print(f"  ✗ flexcode.models.ollama_model - {e}")
        return False

    try:
        from flexcode.tools.files import get_file_tools
        print("  ✓ flexcode.tools.files")
    except ImportError as e:
        print(f"  ✗ flexcode.tools.files - {e}")
        return False

    try:
        from flexcode.tools.bash import get_bash_tool
        print("  ✓ flexcode.tools.bash")
    except ImportError as e:
        print(f"  ✗ flexcode.tools.bash - {e}")
        return False

    try:
        from flexcode.tools.git import get_git_tools
        print("  ✓ flexcode.tools.git")
    except ImportError as e:
        print(f"  ✗ flexcode.tools.git - {e}")
        return False

    try:
        from flexcode.core.config import Config
        print("  ✓ flexcode.core.config")
    except ImportError as e:
        print(f"  ✗ flexcode.core.config - {e}")
        return False

    try:
        from flexcode.core.conversation import ConversationManager
        print("  ✓ flexcode.core.conversation")
    except ImportError as e:
        print(f"  ✗ flexcode.core.conversation - {e}")
        return False

    try:
        from flexcode.cli import FlexCodeCLI
        print("  ✓ flexcode.cli")
    except ImportError as e:
        print(f"  ✗ flexcode.cli - {e}")
        return False

    return True


def test_file_structure():
    """Test that all required files exist."""
    print("\nTesting file structure...")

    required_files = [
        "flexcode/__init__.py",
        "flexcode/main.py",
        "flexcode/cli.py",
        "flexcode/models/__init__.py",
        "flexcode/models/base.py",
        "flexcode/models/claude.py",
        "flexcode/models/deepseek.py",
        "flexcode/models/ollama_model.py",
        "flexcode/tools/__init__.py",
        "flexcode/tools/files.py",
        "flexcode/tools/bash.py",
        "flexcode/tools/git.py",
        "flexcode/core/__init__.py",
        "flexcode/core/config.py",
        "flexcode/core/conversation.py",
        "config.yaml.example",
        "README.md",
        "requirements.txt",
    ]

    all_exist = True
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} - missing")
            all_exist = False

    return all_exist


def main():
    """Run all tests."""
    print("="*60)
    print("FlexCode Installation Test")
    print("="*60)

    # Test imports
    imports_ok = test_imports()

    # Test FlexCode modules
    modules_ok = test_flexcode_modules()

    # Test file structure
    files_ok = test_file_structure()

    # Summary
    print("\n" + "="*60)
    if imports_ok and modules_ok and files_ok:
        print("✓ All tests passed! FlexCode is ready to use.")
        print("\nNext steps:")
        print("1. Create config file: python -m flexcode.main --create-config")
        print("2. Edit config.yaml with your API keys")
        print("3. Run FlexCode: python -m flexcode.main")
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues above.")
        if not imports_ok:
            print("\nInstall missing dependencies: pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
