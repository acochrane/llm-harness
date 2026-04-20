# LLM Harness Connection Fix Guide

## Problem
Connection refused error when trying to generate LLM responses. Ollama service is not running.

## Root Cause
The `llm-harness/config.yaml` configures the provider to use `http://192.168.1.171:11434` but Ollama is not running on that host or anywhere else accessible.

## Solutions

### Option 1: Install Ollama Locally (Recommended)

**Without sudo:**

```bash
# Download Ollama binary to home directory
cd ~
wget https://ollama.com/download/ollama-linux-amd64 -O ollama
chmod +x ollama

# Run Ollama server in background
nohup ~/ollama serve > ~/ollama.log 2>&1 &

# Wait for server to start (3 seconds)
sleep 3

# Test connection
curl http://localhost:11434/api/tags

# Pull glm-4.7-flash model (first run takes time)
~/ollama pull glm-4.7-flash

# Verify model is available
curl http://localhost:11434/api/tags | grep glm-4.7-flash
```

**To stop Ollama:**
```bash
pkill -f "ollama serve"
```

### Option 2: Use LM Studio (No sudo, no binaries)

1. Download and install LM Studio: https://lmstudio.ai
2. Launch LM Studio
3. Search for "glm-4.7-flash"
4. Download the model
5. Start the local server (opens on http://localhost:1234)
6. Update config.yaml to use `http://localhost:1234/v1`

### Option 3: Use LocalAI

```bash
# Install with Docker (requires docker)
docker run -p 8080:8080 -v $(pwd)/localai-config.yaml:/config.yaml localai/localai:latest
```

## Updated Configuration

After setting up Ollama, verify your `config.yaml`:

```yaml
providers:
  ollama_local:
    type: ollama
    baseUrl: http://localhost:11434
    apiKey: OLLAMA_API_KEY
    models:
    - id: glm-4.7-flash
      name: glm-4.7-flash
      contextWindow: 128000
      maxTokens: 8192

agent:
  defaultModel: ollama_local/glm-4.7-flash
```

## Testing the Connection

Once Ollama is running:

```bash
cd /home/lestat/.openclaw/workspace/llm-harness

# Test the CLI
python3 main.py

# Try sending a message - should work without errors
```

## Expected Error After Fix

Before fix:
```
Error: [Errno 111] Connection refused
```

After fix:
```
LLM Harness

Your AI-powered assistant with:
  • Command execution tools
  • File operations
  • Memory integration
  • Safe and secure execution

Type /help for available commands
[bold blue]LLM Harness[/bold blue]: Test message
Thinking...
AI: [Your response here]
```

## Notes

- Ollama serves on port 11434 by default
- The first model pull takes significant time (5-30 minutes depending on network)
- Ollama downloads models to `~/.ollama`
- Server starts automatically when `ollama serve` runs
- No authentication required for local connection