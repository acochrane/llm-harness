# Ollama Setup for LLM Harness

## Quick Start

Run this command to install Ollama locally:

```bash
cd /home/lestat/.openclaw/workspace/llm-harness
bash setup_ollama.sh
```

## Manual Setup

If the script fails, follow these steps manually:

### 1. Download Ollama

```bash
cd ~
curl -L https://ollama.com/download.sh | bash
```

### 2. Start Server

```bash
nohup ~/ollama serve > ~/ollama.log 2>&1 &
```

### 3. Test Connection

```bash
sleep 3
curl http://localhost:11434/api/tags
```

### 4. Pull GLM-4.7 Model

```bash
~/ollama pull glm-4.7-flash
```

### 5. Verify

```bash
curl http://localhost:11434/api/tags | grep glm-4.7-flash
```

## Running LLM Harness

```bash
cd /home/lestat/.openclaw/workspace/llm-harness
python3 main.py
```

## Troubleshooting

**Server won't start:**
```bash
# Check logs
cat ~/ollama.log

# Kill existing processes
pkill -9 ollama
pkill -9 ollama serve

# Restart
nohup ~/ollama serve > ~/ollama.log 2>&1 &
```

**Connection refused:**
- Make sure server is running: `curl http://localhost:11434/api/tags`
- Check firewall: `sudo ufw allow 11434`

**No models:**
- Pull the model: `~/ollama pull glm-4.7-flash`
- Check available models: `curl http://localhost:11434/api/tags`

## Stopping Ollama

```bash
pkill -f 'ollama serve'
```