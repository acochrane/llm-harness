# LLM Harness Project Requirements

## Overview

Build a Python-based LLM agent harness that follows the human-readable structure and philosophy of OpenClaw. The harness should be extensible, maintainable, and provide a solid foundation for building AI-powered applications.

## Core Philosophy

- **Human-readable structure** - Documents mirror OpenClaw's philosophy (AGENTS.md, BOOTSTRAP.md, HEARTBEAT.md, IDENTITY.md, SOUL.md, TOOLS.md, USER.md)
- **Extensible** - Easy to add new tools, memory backends, and communication channels
- **Testable** - Clear separation of concerns with unit and integration tests
- **Safe** - Proper input sanitization, command execution with sandboxing
- **Transparent** - Configuration is human-readable and version-controlled

## Directory Structure

```
llm-harness/
├── AGENTS.md           # Agent orchestration documentation
├── BOOTSTRAP.md        # Setup and initialization guide
├── HEARTBEAT.md        # Periodic task checklist
├── IDENTITY.md         # Agent personality and purpose
├── SOUL.md             # Core philosophy and design principles
├── TOOLS.md            # Tool-specific implementation notes
├── USER.md             # User information and context
├── config.yaml         # Main configuration (similar to openclaw.json)
├── main.py             # CLI entry point (rich interactive CLI)
├── requirements.txt    # Python dependencies
├── pyproject.toml      # Project metadata and tooling
├── README.md           # Project overview and usage
├── core/
│   ├── __init__.py
│   ├── agent.py        # Core agent logic and orchestration
│   ├── memory.py       # Memory module (MemPalace integration)
│   ├── auth.py         # Authorization by tool
│   └── config.py       # Configuration loading and validation
├── tools/
│   ├── __init__.py
│   ├── base.py         # Base tool class and interface
│   ├── commands.py     # Command execution tools
│   ├── file_ops.py     # File system operations
│   ├── web_search.py   # Web search integration
│   └── custom.py       # Custom tool implementations
├── memory/
│   ├── __init__.py
│   ├── mempalace.py    # MemPalace integration module
│   ├── memory_store.py # Memory storage abstraction
│   └── context.py      # Context construction and management
├── cli/
│   ├── __init__.py
│   ├── main.py         # Rich CLI setup and commands
│   ├── interactive.py  # Interactive shell mode
│   └── commands.py     # CLI command implementations
├── auth/
│   ├── __init__.py
│   ├── policy.py       # Authorization policy engine
│   ├── tools.py        # Tool permission definitions
│   └── users.py        # User/agent authentication
├── tests/
│   ├── __init__.py
│   ├── test_agent.py
│   ├── test_memory.py
│   ├── test_auth.py
│   ├── test_tools.py
│   └── test_cli.py
└── docs/
    ├── architecture.md  # System design documentation
    ├── api.md          # API reference
    └── CONTRIBUTING.md # Development guide
```

## Key Features

### 1. Configuration (config.yaml)

Human-readable YAML configuration following OpenClaw's style:

```yaml
# Provider configuration
providers:
  ollama_local:
    type: ollama
    baseUrl: http://localhost:11434/v1
    apiKey: OLLAMA_API_KEY
    models:
      - id: glm-4.7-flash
        name: glm-4.7-flash
        contextWindow: 128000
        maxTokens: 8192

# Agent configuration
agent:
  defaultModel: ollama_local/glm-4.7-flash
  models:
    ollama_local/glm-4.7-flash: {}

# Authorization configuration
auth:
  tools:
    - tool: commands.exec
      allowed: true
      requireApproval: false
    - tool: commands.exec
      allowed: false
      requireApproval: true
  users:
    - name: admin
      role: owner
    - name: user
      role: operator

# Memory configuration
memory:
  providers:
    - type: mempalace
      wing: general
    - type: memory_store
      path: ~/.llm-harness/memory
  contextLength: 128000
  autoMine: true

# Tool configuration
tools:
  enabled:
    - commands
    - file_ops
    - web_search
    - custom

# CLI configuration
cli:
  theme: default
  interactive: true
  autoSaveHistory: true
```

### 2. Tool Provider with Authorization

**Authorization by tool:**

- Tools require explicit authorization
- Users can be granted/restricted access to specific tools
- Configurable approval requirements per tool
- Audit logging for tool usage

**Tool Interface:**

```python
class Tool:
    def __init__(self, name, description, auth_required=True, approval_required=False):
        self.name = name
        self.description = description
        self.auth_required = auth_required
        self.approval_required = approval_required

    async def execute(self, *args, **kwargs):
        raise NotImplementedError

    async def validate(self, user, request):
        """Validate user has access to this tool"""
        pass
```

**Authorization Policy:**

```python
class AuthorizationPolicy:
    async def check_tool_access(self, user, tool_name):
        """Check if user can access tool"""
        pass

    async def check_command_approval(self, user, command):
        """Check if command needs approval"""
        pass
```

### 3. Command Execution Tools

**Safe command execution:**

- Input sanitization
- Command whitelisting/blacklisting
- Timeout limits
- Output truncation
- Sandboxing options (read-only, workspace-write, full)

**Implementation:**

```python
class CommandTool(Tool):
    async def execute(self, command: str, timeout: int = 30, sandbox: str = "read-only"):
        """Execute shell command safely"""
        pass
```

**Trusted commands:**
- `ls`, `cat`, `head`, `tail`, `grep`, `find`
- File operations with path validation

### 4. Memory Module

**MemPalace Integration:**

- Semantic search over MemPalace memories
- Context construction from multiple sources
- Always-on memory agent for background operations
- Memory persistence and retrieval

**Memory Store Abstraction:**

```python
class MemoryStore(Tool):
    async def store(self, data: str, category: str, tags: list = []):
        """Store data in memory"""
        pass

    async def retrieve(self, query: str, limit: int = 10) -> list:
        """Retrieve relevant memories"""
        pass

    async def mine(self, source: str, wing: str = "general"):
        """Mine memories from a source"""
        pass
```

**Context Construction:**

```python
class ContextBuilder:
    async def build_context(self, query: str, user: str) -> dict:
        """Build context from multiple sources"""
        pass
```

### 5. Rich CLI

**Interactive terminal:**

- Rich library for beautiful formatting
- Progress bars and spinners
- Color-coded output
- Command history with auto-complete
- Interactive mode with `/help` commands

**Features:**

```bash
# Interactive mode
$ llm-harness

# Execute command
$ /exec ls -la

# Query memory
$ /mem search "recent decisions"

# List available tools
$ /tools

# Set model
$ /model ollama_local/glm-4.7-flash

# Exit
$ /exit
```

**Additional channels (future):**

- Web interface (Flask/FastAPI)
- Discord bot
- Slack integration
- API endpoints

### 6. Documentation Files

Following OpenClaw's structure:

**AGENTS.md:**
- Agent orchestration patterns
- Task delegation strategies
- Multi-agent coordination

**BOOTSTRAP.md:**
- Installation steps
- First-time setup
- Configuration guide

**HEARTBEAT.md:**
- Periodic task checklist
- Memory mining schedule
- Health checks

**IDENTITY.md:**
- Agent personality
- Purpose and role
- Vibe and communication style

**SOUL.md:**
- Core philosophy
- Design principles
- Decision-making process

**TOOLS.md:**
- Tool-specific notes
- Implementation details
- Custom tool examples

**USER.md:**
- User information
- Preferences
- Contact details

## Technical Requirements

### Python Dependencies

```
# Core dependencies
rich>=13.0.0          # Beautiful CLI
pyyaml>=6.0           # Configuration
aiohttp>=3.9.0        # Async HTTP
pydantic>=2.5.0       # Data validation
jinja2>=3.1.0         # Template engine

# Memory and storage
mempalace>=0.1.0      # MemPalace client
numpy>=1.24.0         # Numerical operations

# Testing
pytest>=7.4.0         # Testing framework
pytest-asyncio>=0.21.0
pytest-cov>=4.1.0

# Development
black>=23.0.0         # Code formatting
ruff>=0.1.0           # Linting
mypy>=1.5.0           # Type checking
```

### Code Style

- Follow PEP 8 guidelines
- Type hints for all public functions
- Docstrings for all public methods
- Async/await for I/O operations
- Context managers for resources

### Security Requirements

- Input validation and sanitization
- Command execution in sandboxed environments
- API key management (env variables, config)
- Rate limiting for external APIs
- Audit logging for sensitive operations

### Performance Requirements

- Fast context construction (< 1s for typical queries)
- Parallel tool execution where possible
- Caching for frequently accessed memories
- Efficient memory indexing and retrieval

## Development Phases

### Phase 1: Foundation (Week 1)
- ✅ Set up project structure
- ✅ Implement basic configuration system
- ✅ Create tool interface and base implementation
- ✅ Build authorization framework
- ✅ Basic CLI with rich library

### Phase 2: Core Features (Week 2)
- ✅ Implement command execution tool
- ✅ Add file operations tool
- ✅ Integrate MemPalace for memory storage
- ✅ Build context construction module
- ✅ Add memory auto-mining capabilities

### Phase 3: Integration (Week 3)
- ✅ Connect CLI to agent core
- ✅ Implement interactive shell mode
- ✅ Add command history and auto-complete
- ✅ Build documentation files
- ✅ Write unit tests

### Phase 4: Polish (Week 4)
- ✅ Add web interface (basic)
- ✅ Implement additional tool examples
- ✅ Security hardening
- ✅ Performance optimization
- ✅ User guide and tutorials

## Success Criteria

1. **Usability**: Simple CLI that feels like a natural conversation
2. **Reliability**: No crashes, proper error handling
3. **Security**: Commands are safe, inputs are validated
4. **Performance**: Fast enough for real-time interaction
5. **Extensibility**: Easy to add new tools and backends
6. **Documentation**: Clear guides and API reference
7. **Testability**: High code coverage (>80%)

## Future Enhancements

- **Multi-agent system**: Coordinate multiple specialized agents
- **Plugin architecture**: Load custom tools/plugins dynamically
- **Web UI**: Browser-based interface
- **Mobile app**: Mobile client with sync
- **Collaboration features**: Share memories and contexts
- **Advanced memory**: Semantic search, memory embeddings
- **Analytics dashboard**: Track agent usage and performance

## Notes

- All configuration should be version-controlled
- Secrets should never be committed (use env vars)
- Test with real-world scenarios
- Iterative development with user feedback
- Keep philosophy: "Human-readable, maintainable, safe"