# FlexCode Quick Start Guide

Get up and running with FlexCode in 5 minutes!

## Step 1: Install Dependencies

```bash
cd /home/ralf/flexcode

# Activate virtual environment (if exists)
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

## Step 2: Create Configuration

```bash
# Create example config
python -m flexcode.main --create-config

# Copy to actual config
cp config.yaml.example config.yaml
```

## Step 3: Add API Keys

Edit `config.yaml` and add your API keys:

```yaml
models:
  claude:
    api_key: sk-ant-api03-YOUR-KEY-HERE

  deepseek:
    api_key: sk-YOUR-KEY-HERE
```

Or set environment variables:

```bash
export ANTHROPIC_API_KEY="sk-ant-api03-YOUR-KEY"
export DEEPSEEK_API_KEY="sk-YOUR-KEY"
```

## Step 4: Run FlexCode

```bash
# Using virtual environment
./run.sh

# Or directly
python -m flexcode.main

# Start with specific model
python -m flexcode.main --model deepseek
```

## Step 5: Try It Out!

Once FlexCode starts, try these commands:

```
> /help
# Shows all available commands

> Create a Python file called test.py with a function that adds two numbers
# FlexCode will create the file for you

> Read the file test.py
# FlexCode will read and display the contents

> /models
# Shows all configured models

> /model ollama
# Switch to Ollama (if installed)

> /exit
# Exit FlexCode
```

## Using Ollama (Local Models)

1. Install Ollama: https://ollama.ai

2. Pull a model:
```bash
ollama pull llama3.1
```

3. Start Ollama server:
```bash
ollama serve
```

4. In FlexCode:
```
> /model ollama
```

## Troubleshooting

### "No module named 'anthropic'"
```bash
pip install -r requirements.txt
```

### "API key not found"
Make sure your `config.yaml` has the correct API keys or set environment variables.

### "Ollama connection failed"
Ensure Ollama is running: `ollama serve`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out example sessions in README.md
- Customize the system prompt in config.yaml
- Add your own tools in flexcode/tools/

## Testing Your Installation

Run the test script to verify everything is working:

```bash
python test_installation.py
```

You should see all green checkmarks (✓) if everything is installed correctly.

## Getting Help

- Type `/help` in FlexCode for command reference
- Check README.md for detailed documentation
- Review config.yaml.example for configuration options

Happy coding with FlexCode!
