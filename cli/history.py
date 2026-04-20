"""History module for CLI command history with persistent storage."""
import os
from pathlib import Path
from typing import List, Optional
import readline


# Default history file location
DEFAULT_HISTORY_FILE = Path.home() / ".llm-harness_history"


class HistoryManager:
    """Manages command history with persistent storage."""

    def __init__(self, history_file: Optional[Path] = None):
        """
        Initialize history manager.

        Args:
            history_file: Path to history file. Defaults to ~/.llm-harness_history
        """
        self.history_file = history_file or DEFAULT_HISTORY_FILE
        self._ensure_history_file()

    def _ensure_history_file(self):
        """Ensure history file exists."""
        self.history_file.parent.mkdir(parents=True, exist_ok=True)

    def load(self):
        """Load history from file into readline."""
        try:
            # Clear current readline history first
            readline.clear_history()

            # Load from file
            if self.history_file.exists():
                readline.read_history_file(self.history_file)
        except Exception as e:
            print(f"Error loading history: {e}")

    def save(self):
        """Save current history to file."""
        try:
            # Save readline history
            readline.write_history_file(self.history_file)
        except Exception as e:
            print(f"Error saving history: {e}")

    def get_history(self) -> List[str]:
        """
        Get current history as list.

        Returns:
            List of commands in history
        """
        length = readline.get_current_history_length()
        return [readline.get_history_item(i) for i in range(1, length + 1)]

    def add(self, command: str):
        """
        Add command to history.

        Args:
            command: Command string to add
        """
        # Don't save empty commands
        if not command.strip():
            return

        # Check if command is already at the end of history
        # readline doesn't prevent duplicates, but we want to avoid redundant entries
        current_history = self.get_history()
        if current_history and current_history[-1] == command:
            return

        readline.add_history(command)

    def clear(self):
        """Clear current history."""
        readline.clear_history()

    def limit(self, max_size: int = 1000):
        """
        Limit history size and trim old entries.

        Args:
            max_size: Maximum number of commands to keep
        """
        try:
            # Get current history from file if it exists
            history = []
            if self.history_file.exists():
                with open(self.history_file, 'r') as f:
                    history = [line.strip() for line in f if line.strip()]

            # Keep only last max_size entries
            if len(history) > max_size:
                history = history[-max_size:]

                # Clear readline history
                readline.clear_history()

                # Add limited history back to readline
                for cmd in history:
                    readline.add_history(cmd)

                # Save to file
                with open(self.history_file, 'w') as f:
                    for cmd in history:
                        f.write(cmd + '\n')
        except Exception as e:
            print(f"Error limiting history: {e}")


# Global history manager instance
_global_history = None


def get_history_manager(history_file: Optional[Path] = None) -> HistoryManager:
    """
    Get or create global history manager.

    Args:
        history_file: Path to history file

    Returns:
        HistoryManager instance
    """
    global _global_history
    if _global_history is None:
        _global_history = HistoryManager(history_file)
    return _global_history