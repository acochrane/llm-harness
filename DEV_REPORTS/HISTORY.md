# LLM Harness History Feature

## Overview

The LLM Harness CLI now includes terminal-style command history, allowing users to:

- **Navigate previous commands** using up/down arrow keys
- **Persist history across sessions** to ~/.llm-harness_history
- **Automatically save/load** commands between invocations

## Implementation

### Core Components

#### 1. History Module (`cli/history.py`)

The `HistoryManager` class provides:

- **Persistent storage**: Commands are saved to `~/.llm-harness_history`
- **Auto-load on startup**: History is automatically loaded when CLI starts
- **Auto-save on exit**: History is automatically saved when CLI exits
- **Readline integration**: Uses Python's `readline` module for arrow key navigation

#### 2. Main CLI Integration (`cli/main.py`)

The main CLI has been modified to:

- Initialize and load history on startup
- Save history automatically on exit
- Add each user command to history
- Display history navigation hint to users

## Features

### Command History Navigation

- **↑ (Up arrow)**: Navigate to previous commands
- **↓ (Down arrow)**: Navigate to next commands
- **Return**: Execute selected command from history

### History Management

- **Automatic persistence**: Commands persist across sessions
- **No duplicates**: Only new commands are added to history
- **Empty command filtering**: Empty input is not saved
- **History limiting**: Configurable maximum history size (default: 1000)

## Usage

### Basic Usage

Simply use the CLI as normal. Commands you type will be automatically saved to history:

```bash
cd /home/lestat/.openclaw/workspace/llm-harness
python3 -m cli.main
```

### Example Session

```
LLM Harness

Your AI-powered assistant with:
  • Command execution tools
  • File operations
  • Memory integration
  • Safe and secure execution

Type /help for available commands
Use ↑↓ arrow keys for command history

[bold blue]LLM Harness[/bold blue]: /help
...
[bold blue]LLM Harness[/bold blue]: /status
[bold blue]LLM Harness[/bold blue]: /exit
```

### Configurable History File

You can specify a custom history file location:

```python
from cli.history import HistoryManager

# Use custom history file
history = HistoryManager(history_file=Path("/custom/path/.my_history"))
```

## API Reference

### HistoryManager Class

```python
class HistoryManager:
    """Manages command history with persistent storage."""

    def __init__(self, history_file: Optional[Path] = None)
        """Initialize history manager."""
    
    def load() -> None
        """Load history from file into readline."""
    
    def save() -> None
        """Save current history to file."""
    
    def get_history() -> List[str]
        """Get current history as list."""
    
    def add(command: str) -> None
        """Add command to history."""
    
    def clear() -> None
        """Clear current history."""
    
    def limit(max_size: int = 1000) -> None
        """Limit history size and trim old entries."""
```

### Global Function

```python
def get_history_manager(history_file: Optional[Path] = None) -> HistoryManager
    """Get or create global history manager instance."""
```

## Testing

Run the test suite to verify history functionality:

```bash
cd /home/lestat/.openclaw/workspace/llm-harness
python3 test_history.py
```

All tests should pass, demonstrating:

- ✓ Basic history management
- ✓ Load and save operations
- ✓ History limiting
- ✓ Readline integration

## Files Modified

1. `cli/history.py` - New history management module
2. `cli/main.py` - Integrated history into CLI
3. `cli/__init__.py` - Exported history module
4. `test_history.py` - Test suite for history features

## Notes

- History is stored as plain text, one command per line
- History file format is compatible with bash/zsh history
- The feature works on Unix-like systems with Python's readline module
- History persists automatically; no manual management required