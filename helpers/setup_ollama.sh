#!/bin/bash
# LLM Harness - Ollama Setup Script
# This script installs and configures Ollama locally without sudo

set -e

echo "=== LLM Harness Ollama Setup ==="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo "Error: Please run this script without sudo"
    exit 1
fi

# Create ollama binary
echo "[1/4] Downloading Ollama binary..."
cd ~
rm -f ollama ollama.log

# Try different download methods
if command -v wget &> /dev/null; then
    wget https://ollama.com/download/ollama-linux-amd64 -O ollama 2>&1 | tail -5
elif command -v curl &> /dev/null; then
    curl -L https://ollama.com/download.sh | bash 2>&1
else
    echo "Error: Neither wget nor curl is installed"
    exit 1
fi

chmod +x ollama

echo "[2/4] Starting Ollama server..."
nohup ~/ollama serve > ~/ollama.log 2>&1 &
echo "Ollama server started in background"
echo "PID: $(pgrep -f 'ollama serve')"

echo "[3/4] Waiting for server to start..."
sleep 5

echo "[4/4] Testing connection..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✓ Ollama server is running!"
else
    echo "⚠ Server may still be starting. Check logs: cat ~/ollama.log"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To test the connection, run:"
echo "  curl http://localhost:11434/api/tags"
echo ""
echo "To pull the glm-4.7-flash model:"
echo "  ~/ollama pull glm-4.7-flash"
echo ""
echo "To stop the server:"
echo "  pkill -f 'ollama serve'"
echo ""
echo "To run the LLM harness:"
echo "  cd /home/lestat/.openclaw/workspace/llm-harness"
echo "  python3 main.py"
echo ""

# Save the path
mkdir -p ~/.local/bin
ln -sf ~/ollama ~/.local/bin/ollama
echo "Added ollama to PATH: ~/.local/bin/ollama"