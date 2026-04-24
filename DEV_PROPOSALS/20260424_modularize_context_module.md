# Dev Report: Modularizing Context Preparation

**Date:** 2026-04-24  
**Author:** Scout (AI assistant)  
**Status:** Proposal / Design Phase  
**Priority:** High (foundational for future extensibility)

---

## Problem Statement

Currently, the LLM harness constructs system prompts in an ad-hoc manner within `cli/main.py` via the `get_enhanced_system_prompt()` function. This approach has several limitations:

1. **Tight coupling**: Context construction logic is scattered and tied to CLI
2. **Limited experimentation**: Hard to test alternative prompt structures or file injection strategies
3. **Maintenance burden**: Adding new context sources requires modifying the CLI
4. **No abstraction**: No clear separation between "what context to include" vs "how to format it"

---

## Proposed Solution: New `context` Module

Create a dedicated `core/context.py` module responsible for assembling context from workspace files. This module would be independent of the CLI and provider logic.

### Architecture Overview

```
core/
├── context.py          # NEW: Context assembly logic
├── llm_engine.py       # Uses context module
├── provider_manager.py # Provider selection
└── config.py           # Configuration loading

cli/
└── main.py             # Now just orchestrates, doesn't construct prompts
```

---

## Module Design: `core/context.py`

### Core Components

#### 1. **ContextSource** (Protocol/Base Class)
```python
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

class ContextSource(ABC):
    """Abstract base for all context sources."""
    
    @abstractmethod
    def load(self, workspace_dir: Path) -> str:
        """Load context content from source."""
        pass
    
    @abstractmethod
    def should_load(self, session_type: str) -> bool:
        """Determine if this source should be loaded based on session type."""
        pass
```

#### 2. **WorkspaceFileSource** (Concrete Implementation)
```python
class WorkspaceFileSource(ContextSource):
    """Loads a specific workspace file."""
    
    def __init__(self, filename: str, load_condition: Optional[callable] = None):
        self.filename = filename
        self.load_condition = load_condition or (lambda session_type: True)
    
    def load(self, workspace_dir: Path) -> str:
        file_path = workspace_dir / self.filename
        if file_path.exists():
            return f"""<workspace-file path="{file_path}">\n{file_path.read_text()}\n</workspace-file>"""
        return ""
    
    def should_load(self, session_type: str) -> bool:
        return self.load_condition(session_type)
```

#### 3. **SessionTypeConditions** (Simple Conditions)
```python
# Simple conditions based only on session type
MEMORY_LOAD_CONDITION = lambda st: st == "main"
DEFAULT_LOAD_CONDITION = lambda st: True  # Always load
```

#### 4. **ContextBuilder** (Main Orchestrator)
```python
class ContextBuilder:
    """Builds system prompts from workspace files only."""
    
    def __init__(self, workspace_dir: Path):
        self.workspace_dir = workspace_dir
        self.sources: List[ContextSource] = []
    
    def add_source(self, source: ContextSource):
        """Register a context source."""
        self.sources.append(source)
    
    def build_system_prompt(self, session_type: str = "main") -> str:
        """Assemble system prompt from all active sources.
        
        Args:
            session_type: "main", "group", "isolated", etc.
            
        Returns:
            Concatenated workspace file contents (system prompt only)
        """
        parts = []
        
        for source in self.sources:
            if source.should_load(session_type):
                content = source.load(self.workspace_dir)
                if content.strip():
                    parts.append(content)
        
        return "\n\n".join(parts)
```

---

## Predefined Context Sources

### Default Sources (in `core/context_sources.py`)

```python
DEFAULT_SOURCES = [
    # Core identity files (always loaded)
    WorkspaceFileSource("AGENTS.md"),
    WorkspaceFileSource("SOUL.md"),
    WorkspaceFileSource("USER.md"),
    WorkspaceFileSource("TOOLS.md"),
    WorkspaceFileSource("IDENTITY.md"),
    
    # Conditional sources based on session_type
    WorkspaceFileSource(
        "MEMORY.md",
        load_condition=MEMORY_LOAD_CONDITION  # Main sessions only
    ),
    
    # Daily logs (always loaded, but most recent 2)
    DailyLogSource(max_days=2),
    
    # HEARTBEAT.md is loaded always; heartbeat detection is done in CLI
    # CLI checks if user message matches heartbeat pattern and handles accordingly
]
```

**Note:** HEARTBEAT.md is loaded into system context when needed, but the **decision** to treat a message as a heartbeat poll happens in the CLI, not the context builder.

---

## Usage in `cli/main.py`

### Before (Current)
```python
def get_enhanced_system_prompt() -> str:
    # ... hardcoded prompt construction ...
    return """You are a helpful AI assistant..."""

# CLI mixes everything
conversation_history = [
    {"role": "system", "content": get_enhanced_system_prompt()},
    {"role": "user", "content": user_input}
]
```

### After (Proposed)
```python
from core.context import ContextBuilder, load_default_sources

# In main(), after loading config
workspace_dir = Path(__file__).parent
context_builder = ContextBuilder(workspace_dir)
context_builder.sources = load_default_sources()

# In handle_command():
def handle_command(user_input: str):
    # 1. Check for / commands (context switches)
    if user_input.startswith("/"):
        return self.handle_slash_command(user_input)
    
    # 2. Handle heartbeat detection (CLI responsibility)
    if self.is_heartbeat_poll(user_input):
        return self.handle_heartbeat()
    
    # 3. Build system prompt ONLY (no user_input!)
    system_prompt = context_builder.build_system_prompt(
        session_type="main"  # Simple static condition only
    )
    
    # 4. Build conversation history (CLI responsibility)
    conversation_history = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input},
        # ... previous history from storage
    ]
    
    # 5. Send to LLM
    response = await llm_engine.generate(model, conversation_history)
```

**Key Changes:**
- ContextBuilder never sees `user_input`
- `/` commands and heartbeat detection handled in CLI
- Session type is simple metadata, not dynamic message content

---

## Benefits

### 1. **Testability**
```python
# Unit tests become trivial
def test_memory_not_loaded_in_group_chat():
    builder = ContextBuilder(test_workspace)
    builder.sources = load_default_sources()
    
    prompt = builder.build_system_prompt(session_type="group")
    
    assert "MEMORY.md" not in prompt
```

### 2. **Experimentation**
```python
# Test alternative prompt structures
builder.sources = [
    WorkspaceFileSource("SOUL.md"),
    WorkspaceFileSource("USER.md"),
    WorkspaceFileSource("AGENTS.md"),
    # Different order, different result
]
```

### 3. **Extensibility**
```python
# Add new sources without touching CLI
class WebContextSource(ContextSource):
    """Fetches context from URLs."""
    def load(self, workspace_dir: Path) -> str:
        # Fetch and return content
        pass
    
    def should_load(self, session_type: str) -> bool:
        return session_type == "main"

# Or add external context
class APIContextSource(ContextSource):
    """Fetches context from external APIs."""
    def load(self, workspace_dir: Path) -> str:
        # Calendar, email, weather, etc.
        pass
    
    def should_load(self, session_type: str) -> bool:
        return session_type == "main"
```

### 4. **Separation of Concerns**
- **CLI**: User interaction, `/` commands, heartbeat detection, conversation history
- **Context**: System prompt assembly from workspace files only
- **LLM Engine**: Model selection, generation
- **Providers**: API integration

**Critical Design Decision:** ContextBuilder never receives or processes `user_input`. It only loads files based on simple `session_type` conditions.

---

## Implementation Plan

### Phase 1: Core Module (Priority: High)
- [ ] Create `core/context.py` with `ContextBuilder`, `ContextSource`
- [ ] Implement `WorkspaceFileSource` and basic conditions
- [ ] Migrate existing `get_enhanced_system_prompt()` logic
- [ ] Add unit tests

### Phase 2: Daily Log Support (Priority: Medium)
- [ ] Implement `DailyLogSource` for YYYY-MM-DD.md files
- [ ] Add logic to load most recent N logs

### Phase 3: Advanced Features (Priority: Low)
- [ ] Add `MemoryPalaceSource` for dynamic memory injection
- [ ] Add `WebContextSource` for live data
- [ ] Add `SessionTypeCondition` for group/main isolation

### Phase 4: Configuration (Priority: Low)
- [ ] Allow `config.yaml` to enable/disable sources
- [ ] Add source ordering configuration
- [ ] Add `/context` command to view current system prompt

---

## Testing Strategy

```python
# tests/test_context.py
import pytest
from pathlib import Path
from core.context import ContextBuilder, WorkspaceFileSource

def test_workspace_file_loads():
    workspace = Path("/tmp/test-workspace")
    (workspace / "test.txt").write_text("Hello, world!")
    
    builder = ContextBuilder(workspace)
    builder.sources = [WorkspaceFileSource("test.txt")]
    
    prompt = builder.build({})
    
    assert "Hello, world!" in prompt

def test_conditional_sources():
    workspace = Path("/tmp/test-workspace")
    (workspace / "memory.txt").write_text("Private data")
    
    builder = ContextBuilder(workspace)
    builder.sources = [
        WorkspaceFileSource("memory.txt", condition=lambda ctx: ctx.get("main"))
    ]
    
    # Main session
    assert "Private data" in builder.build({"main": True})
    
    # Group chat
    assert "Private data" not in builder.build({"main": False})
```

---

## Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Breaking existing behavior | Keep `get_enhanced_system_prompt()` as fallback during migration |
| Performance overhead (file I/O) | Cache file contents, use lazy loading |
| Source ordering complexity | Default order documented, configurable via `config.yaml` |
| Test complexity | Mock workspace directory with `tmp_path` in pytest |

---

## Success Criteria

1. **Functionality**: Current behavior preserved (all files load correctly)
2. **Testability**: >80% code coverage on `context.py`
3. **Extensibility**: New source can be added with <50 lines of code
4. **Performance**: No >10% increase in prompt assembly time
5. **Documentation**: Clear `docs/context.md` explaining the system

---

## Next Steps

1. **Create `core/context.py`** with basic `ContextBuilder` and `WorkspaceFileSource`
2. **Migrate `get_enhanced_system_prompt()`** to use new module
3. **Add unit tests** for core functionality
4. **Refactor daily log loading** into `DailyLogSource`
5. **Document** the new system in `docs/context.md`

---

**Notes:**
- This refactor doesn't change user-facing behavior
- All changes are backward-compatible
- Can be implemented incrementally without breaking the CLI
- Opens the door for future features like dynamic memory injection, external context sources, and session-aware prompting

**Recommendation:** Proceed with Phase 1 immediately. This is foundational work that will make future enhancements (like the multi-step chaining improvements we discussed) much easier to implement.
