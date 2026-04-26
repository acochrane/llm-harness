"""Context Builder Module for LLM Harness.

This module is responsible for assembling system prompts from workspace files.
It provides a flexible, extensible architecture for context injection.

Critical Design Decision: ContextBuilder never receives or processes user_input.
It only loads files based on simple session_type conditions.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, List, Callable
import glob


# Type alias for load condition functions
LoadCondition = Callable[[str], bool]


class ContextSource(ABC):
    """Abstract base class for all context sources."""
    
    @abstractmethod
    def load(self, workspace_dir: Path) -> str:
        """Load context content from source.
        
        Args:
            workspace_dir: The workspace directory path
            
        Returns:
            Content string (empty string if not available)
        """
        pass
    
    @abstractmethod
    def should_load(self, session_type: str) -> bool:
        """Determine if this source should be loaded based on session type.
        
        Args:
            session_type: Type of session ("main", "group", "isolated", etc.)
            
        Returns:
            True if this source should be loaded for this session type
        """
        pass


class WorkspaceFileSource(ContextSource):
    """Loads a specific workspace file as context."""
    
    def __init__(self, filename: str, load_condition: Optional[LoadCondition] = None):
        """Initialize WorkspaceFileSource.
        
        Args:
            filename: Name of the file to load (relative to workspace)
            load_condition: Optional function to determine if file should be loaded
        """
        self.filename = filename
        self.load_condition = load_condition or (lambda session_type: True)
    
    def load(self, workspace_dir: Path) -> str:
        """Load the file content.
        
        Args:
            workspace_dir: The workspace directory path
            
        Returns:
            File content wrapped in XML tags, or empty string if not found
        """
        file_path = workspace_dir / self.filename
        if file_path.exists():
            content = file_path.read_text()
            # Skip empty files
            if not content.strip():
                return ""
            return f"""<workspace-file path="{file_path}">\n{content}\n</workspace-file>"""
        return ""
    
    def should_load(self, session_type: str) -> bool:
        """Check if this file should be loaded for the given session type."""
        return self.load_condition(session_type)


class DailyLogSource(ContextSource):
    """Loads recent daily log files (YYYY-MM-DD.md).
    
    Loads the most recent N daily log files from the memory/ directory.
    """
    
    def __init__(self, max_logs: int = 2, load_condition: Optional[LoadCondition] = None):
        """Initialize DailyLogSource.
        
        Args:
            max_logs: Maximum number of recent logs to load
            load_condition: Optional function to determine if logs should be loaded
        """
        self.max_logs = max_logs
        self.load_condition = load_condition or (lambda session_type: True)
    
    def load(self, workspace_dir: Path) -> str:
        """Load the most recent daily log files.
        
        Args:
            workspace_dir: The workspace directory path
            
        Returns:
            Combined content of recent logs wrapped in XML tags, or empty string
        """
        memory_dir = workspace_dir / "memory"
        if not memory_dir.exists():
            return ""
        
        # Find all YYYY-MM-DD.md files
        pattern = str(memory_dir / "*.md")
        log_files = glob.glob(pattern)
        
        # Filter out non-daily-log files (e.g., __init__.py, mempalace.py)
        # Daily logs should match YYYY-MM-DD.md pattern
        daily_logs = []
        for f in log_files:
            filename = Path(f).name
            # Check if filename matches YYYY-MM-DD.md pattern (13 chars total)
            if len(filename) == 13 and filename[4] == '-' and filename[7] == '-' and filename[10:13] == '.md':
                try:
                    # Verify it's a valid date format
                    year = int(filename[0:4])
                    month = int(filename[5:7])
                    day = int(filename[8:10])
                    if 1900 <= year <= 2100 and 1 <= month <= 12 and 1 <= day <= 31:
                        daily_logs.append(Path(f))
                except ValueError:
                    continue
        
        if not daily_logs:
            return ""
        
        # Sort by filename (which sorts by date) and get most recent
        daily_logs.sort(key=lambda p: p.name, reverse=True)
        recent_logs = daily_logs[:self.max_logs]
        
        parts = []
        for log_file in recent_logs:
            content = log_file.read_text()
            if content.strip():  # Skip empty files
                parts.append(f"""<daily-log path="{log_file}">\n{content}\n</daily-log>""")
        
        if not parts:
            return ""
        
        return "\n\n".join(parts)
    
    def should_load(self, session_type: str) -> bool:
        """Check if daily logs should be loaded for the given session type."""
        return self.load_condition(session_type)


# Default load conditions
MEMORY_LOAD_CONDITION: LoadCondition = lambda st: st == "main"
DEFAULT_LOAD_CONDITION: LoadCondition = lambda st: True


class ContextBuilder:
    """Builds system prompts from workspace files only.
    
    This class is responsible for:
    - Registering context sources
    - Filtering sources based on session type
    - Assembling the final system prompt
    
    Critical: This class never processes user_input. It only loads files.
    """
    
    def __init__(self, workspace_dir: Path):
        """Initialize ContextBuilder.
        
        Args:
            workspace_dir: Path to the workspace directory
        """
        self.workspace_dir = workspace_dir
        self.sources: List[ContextSource] = []
    
    def add_source(self, source: ContextSource):
        """Register a context source.
        
        Args:
            source: A ContextSource instance to add
        """
        self.sources.append(source)
    
    def build_system_prompt(self, session_type: str = "main") -> str:
        """Assemble system prompt from all active sources.
        
        Args:
            session_type: Type of session ("main", "group", "isolated", etc.)
            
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


def load_default_sources() -> List[ContextSource]:
    """Load the default set of context sources.
    
    Returns:
        List of default ContextSource instances
    """
    return [
        # Core identity files (always loaded)
        WorkspaceFileSource("AGENTS.md", DEFAULT_LOAD_CONDITION),
        WorkspaceFileSource("SOUL.md", DEFAULT_LOAD_CONDITION),
        WorkspaceFileSource("USER.md", DEFAULT_LOAD_CONDITION),
        WorkspaceFileSource("TOOLS.md", DEFAULT_LOAD_CONDITION),
        WorkspaceFileSource("IDENTITY.md", DEFAULT_LOAD_CONDITION),
        
        # Conditional sources based on session_type
        WorkspaceFileSource("MEMORY.md", MEMORY_LOAD_CONDITION),
        
        # Daily logs (always loaded, most recent 2)
        DailyLogSource(max_logs=2, load_condition=DEFAULT_LOAD_CONDITION),
        
        # HEARTBEAT.md is loaded into system context when needed
        WorkspaceFileSource("HEARTBEAT.md", DEFAULT_LOAD_CONDITION),
    ]


def create_default_context_builder(workspace_dir: Path) -> ContextBuilder:
    """Create a ContextBuilder with default sources.
    
    Args:
        workspace_dir: Path to the workspace directory
        
    Returns:
        Configured ContextBuilder instance
    """
    builder = ContextBuilder(workspace_dir)
    builder.sources = load_default_sources()
    return builder
