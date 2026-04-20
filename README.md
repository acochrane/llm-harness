# LLM Harness

A Python-based LLM agent framework with a rich command-line interface. Built with extensibility, safety, and maintainability in mind.

## Features

- **CLI Interface**: Beautiful terminal UI using the Rich library
- **Tool System**: Extensible tool framework for commands, file operations, web search
- **Memory Integration**: MemPalace integration for semantic memory storage
- **Configuration**: Human-readable YAML configuration
- **Authorization**: Tool-based access control with configurable approval requirements
- **Safe Execution**: Input validation, command whitelisting, sandboxing options

## Quick Start

### Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running

```bash
# Make main.py executable
chmod +x main.py

# Run in interactive mode
python main.py
```

### Configuration

Edit `config.yaml` to customize:
- Provider settings (Ollama, etc.)
- Agent configuration
- Tool permissions
- Memory settings
- CLI options

## Commands

- `/help` - Show help
- `/tools` - List available tools
- `/exit` - Exit the application
- `/clear` - Clear the screen
- `/status` - Show system status
- `/model <name>` - Set active model
- `/tool <name> <args...>` - Execute a tool
- `/exec <command>` - Execute shell command
- `/mem <query>` - Search memory

## Project Structure

```
llm-harness/
├── main.py                # CLI entry point
├── config.yaml            # Configuration file
├── requirements.txt       # Python dependencies
├── AGENTS.md              # Agent orchestration docs
├── BOOTSTRAP.md           # Setup guide
├── HEARTBEAT.md           # Heartbeat checks
├── IDENTITY.md            # Project identity
├── SOUL.md                # Philosophy and design principles
├── USER.md                # User information
├── README.md              # This file
├── core/                  # Core modules
│   ├── config.py          # Configuration management
├── tools/                 # Tool implementations
│   └── base.py            # Base tool classes
├── memory/                # Memory integration
│   └── mempalace.py       # MemPalace client
├── cli/                   # CLI components
│   └── main.py            # Rich CLI implementation
└── tests/                 # Test suite
```

## Architecture

- **Core**: Configuration, agent logic, authorization
- **Tools**: Command execution, file operations, web search, custom tools
- **Memory**: MemPalace integration, memory store abstraction
- **CLI**: Rich-based interactive terminal

## Development

```bash
# Run tests
pytest tests/

# Format code
black .

# Lint code
ruff check .

# Type checking
mypy .
```

## Future Enhancements

- Web interface (Flask/FastAPI)
- Additional memory backends
- Plugin architecture
- Multi-agent coordination
- Advanced security features
- Analytics and monitoring

## License

MIT License - Feel free to use and modify for your projects.

## Author

Andrew - PhD in Nanoscience and Microsystems Engineering