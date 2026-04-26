"""Tests for the Context Builder module.

These tests verify that the context module correctly:
- Loads workspace files
- Applies conditional loading based on session type
- Handles daily log files
- Skips empty files
- Assembles system prompts correctly
"""

import pytest
from pathlib import Path
import tempfile
import shutil

from core.context import (
    ContextBuilder,
    WorkspaceFileSource,
    DailyLogSource,
    load_default_sources,
    create_default_context_builder,
    MEMORY_LOAD_CONDITION,
    DEFAULT_LOAD_CONDITION
)


class TestWorkspaceFileSource:
    """Tests for WorkspaceFileSource class."""
    
    def test_load_existing_file(self, tmp_path: Path):
        """Test that existing files are loaded correctly."""
        # Create a test file
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, world!")
        
        source = WorkspaceFileSource("test.txt")
        content = source.load(tmp_path)
        
        assert "Hello, world!" in content
        assert f'<workspace-file path="{test_file}">' in content
        assert "</workspace-file>" in content
    
    def test_load_nonexistent_file(self, tmp_path: Path):
        """Test that nonexistent files return empty string."""
        source = WorkspaceFileSource("nonexistent.txt")
        content = source.load(tmp_path)
        
        assert content == ""
    
    def test_load_empty_file(self, tmp_path: Path):
        """Test that empty files return empty string."""
        # Create an empty file
        test_file = tmp_path / "empty.txt"
        test_file.write_text("")
        
        source = WorkspaceFileSource("empty.txt")
        content = source.load(tmp_path)
        
        assert content == ""
    
    def test_load_whitespace_only_file(self, tmp_path: Path):
        """Test that whitespace-only files return empty string."""
        # Create a file with only whitespace
        test_file = tmp_path / "whitespace.txt"
        test_file.write_text("   \n\n   ")
        
        source = WorkspaceFileSource("whitespace.txt")
        content = source.load(tmp_path)
        
        assert content == ""
    
    def test_should_load_always_by_default(self):
        """Test that files load by default for any session type."""
        source = WorkspaceFileSource("test.txt")
        
        assert source.should_load("main") == True
        assert source.should_load("group") == True
        assert source.should_load("isolated") == True
    
    def test_should_load_with_condition(self):
        """Test that files respect load conditions."""
        # Memory load condition - only loads in main session
        source = WorkspaceFileSource("MEMORY.md", MEMORY_LOAD_CONDITION)
        
        assert source.should_load("main") == True
        assert source.should_load("group") == False
        assert source.should_load("isolated") == False
    
    def test_should_load_with_custom_condition(self):
        """Test custom load conditions."""
        custom_condition = lambda st: st in ["main", "group"]
        source = WorkspaceFileSource("test.txt", custom_condition)
        
        assert source.should_load("main") == True
        assert source.should_load("group") == True
        assert source.should_load("isolated") == False


class TestDailyLogSource:
    """Tests for DailyLogSource class."""
    
    def test_load_recent_logs(self, tmp_path: Path):
        """Test that recent daily logs are loaded."""
        # Create memory directory
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        
        # Create some daily log files
        (memory_dir / "2026-04-20.md").write_text("Log entry for April 20")
        (memory_dir / "2026-04-21.md").write_text("Log entry for April 21")
        (memory_dir / "2026-04-22.md").write_text("Log entry for April 22")
        
        source = DailyLogSource(max_logs=2)
        content = source.load(tmp_path)
        
        # Should load the 2 most recent
        assert "Log entry for April 22" in content
        assert "Log entry for April 21" in content
        assert "Log entry for April 20" not in content
    
    def test_load_logs_from_memory_dir(self, tmp_path: Path):
        """Test that logs are loaded from memory/ directory."""
        # Create memory directory
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        
        # Create a daily log file
        (memory_dir / "2026-04-24.md").write_text("Today's log")
        
        source = DailyLogSource(max_logs=1)
        content = source.load(tmp_path)
        
        assert "Today's log" in content
        assert '<daily-log path=' in content
    
    def test_skip_non_daily_files(self, tmp_path: Path):
        """Test that non-daily-log files are skipped."""
        # Create memory directory
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        
        # Create various files
        (memory_dir / "2026-04-24.md").write_text("Daily log")
        (memory_dir / "__init__.py").write_text("# init file")
        (memory_dir / "mempalace.py").write_text("# mempalace module")
        (memory_dir / "random.txt").write_text("Not a daily log")
        (memory_dir / "20260424.md").write_text("Invalid format")
        
        source = DailyLogSource(max_logs=5)
        content = source.load(tmp_path)
        
        # Only the valid daily log should be loaded
        assert "Daily log" in content
        assert "__init__.py" not in content
        assert "mempalace.py" not in content
        assert "random.txt" not in content
    
    def test_empty_logs_skipped(self, tmp_path: Path):
        """Test that empty daily logs are skipped."""
        # Create memory directory
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        
        # Create empty and non-empty logs
        (memory_dir / "2026-04-20.md").write_text("")
        (memory_dir / "2026-04-21.md").write_text("   \n\n   ")
        (memory_dir / "2026-04-22.md").write_text("Valid log")
        
        source = DailyLogSource(max_logs=3)
        content = source.load(tmp_path)
        
        # Only valid log should be loaded
        assert "Valid log" in content
        assert content.count("<daily-log") == 1
    
    def test_no_memory_dir(self, tmp_path: Path):
        """Test that missing memory directory returns empty string."""
        source = DailyLogSource(max_logs=2)
        content = source.load(tmp_path)
        
        assert content == ""
    
    def test_max_logs_limit(self, tmp_path: Path):
        """Test that max_logs parameter limits loaded logs."""
        # Create memory directory
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        
        # Create many daily log files
        for i in range(1, 11):
            date = f"2026-04-{i:02d}.md"
            (memory_dir / date).write_text(f"Log {i}")
        
        # Load only 3 most recent
        source = DailyLogSource(max_logs=3)
        content = source.load(tmp_path)
        
        # Should have exactly 3 logs
        assert content.count("<daily-log") == 3
        assert "Log 10" in content  # Most recent
        assert "Log 9" in content
        assert "Log 8" in content
        assert "Log 7" not in content
    
    def test_should_load_always_by_default(self):
        """Test that daily logs load by default for any session type."""
        source = DailyLogSource(max_logs=2)
        
        assert source.should_load("main") == True
        assert source.should_load("group") == True
        assert source.should_load("isolated") == True


class TestContextBuilder:
    """Tests for ContextBuilder class."""
    
    def test_build_system_prompt_single_file(self, tmp_path: Path):
        """Test building system prompt with a single file."""
        # Create a test file
        (tmp_path / "test.txt").write_text("Test content")
        
        builder = ContextBuilder(tmp_path)
        builder.add_source(WorkspaceFileSource("test.txt"))
        
        prompt = builder.build_system_prompt()
        
        assert "Test content" in prompt
        assert "<workspace-file" in prompt
    
    def test_build_system_prompt_multiple_files(self, tmp_path: Path):
        """Test building system prompt with multiple files."""
        # Create test files
        (tmp_path / "file1.txt").write_text("Content 1")
        (tmp_path / "file2.txt").write_text("Content 2")
        (tmp_path / "file3.txt").write_text("Content 3")
        
        builder = ContextBuilder(tmp_path)
        builder.sources = [
            WorkspaceFileSource("file1.txt"),
            WorkspaceFileSource("file2.txt"),
            WorkspaceFileSource("file3.txt")
        ]
        
        prompt = builder.build_system_prompt()
        
        assert "Content 1" in prompt
        assert "Content 2" in prompt
        assert "Content 3" in prompt
        # Files should be separated by double newline
        assert "\n\n" in prompt
    
    def test_conditional_loading_main_session(self, tmp_path: Path):
        """Test that MEMORY.md loads in main session."""
        # Create MEMORY.md
        (tmp_path / "MEMORY.md").write_text("Private memory content")
        (tmp_path / "AGENTS.md").write_text("Agents content")
        
        builder = ContextBuilder(tmp_path)
        builder.sources = [
            WorkspaceFileSource("AGENTS.md", DEFAULT_LOAD_CONDITION),
            WorkspaceFileSource("MEMORY.md", MEMORY_LOAD_CONDITION)
        ]
        
        prompt = builder.build_system_prompt(session_type="main")
        
        assert "Private memory content" in prompt
        assert "Agents content" in prompt
    
    def test_conditional_loading_group_session(self, tmp_path: Path):
        """Test that MEMORY.md does NOT load in group session."""
        # Create MEMORY.md
        (tmp_path / "MEMORY.md").write_text("Private memory content")
        (tmp_path / "AGENTS.md").write_text("Agents content")
        
        builder = ContextBuilder(tmp_path)
        builder.sources = [
            WorkspaceFileSource("AGENTS.md", DEFAULT_LOAD_CONDITION),
            WorkspaceFileSource("MEMORY.md", MEMORY_LOAD_CONDITION)
        ]
        
        prompt = builder.build_system_prompt(session_type="group")
        
        assert "Private memory content" not in prompt
        assert "Agents content" in prompt
    
    def test_empty_files_skipped(self, tmp_path: Path):
        """Test that empty files are skipped in system prompt."""
        # Create empty and non-empty files
        (tmp_path / "empty.txt").write_text("")
        (tmp_path / "valid.txt").write_text("Valid content")
        
        builder = ContextBuilder(tmp_path)
        builder.sources = [
            WorkspaceFileSource("empty.txt"),
            WorkspaceFileSource("valid.txt")
        ]
        
        prompt = builder.build_system_prompt()
        
        # Empty file should not create an empty <workspace-file> block
        assert "Valid content" in prompt
        # Count workspace-file blocks - should only be 1
        assert prompt.count("<workspace-file") == 1
    
    def test_default_sources(self, tmp_path: Path):
        """Test loading default sources."""
        # Create default workspace files
        (tmp_path / "AGENTS.md").write_text("Agents")
        (tmp_path / "SOUL.md").write_text("Soul")
        (tmp_path / "USER.md").write_text("User")
        (tmp_path / "TOOLS.md").write_text("Tools")
        (tmp_path / "IDENTITY.md").write_text("Identity")
        (tmp_path / "HEARTBEAT.md").write_text("Heartbeat")
        
        builder = create_default_context_builder(tmp_path)
        prompt = builder.build_system_prompt(session_type="main")
        
        assert "Agents" in prompt
        assert "Soul" in prompt
        assert "User" in prompt
        assert "Tools" in prompt
        assert "Identity" in prompt
        assert "Heartbeat" in prompt
    
    def test_default_sources_group_session(self, tmp_path: Path):
        """Test that default sources respect session type in group chat."""
        # Create default workspace files
        (tmp_path / "AGENTS.md").write_text("Agents")
        (tmp_path / "MEMORY.md").write_text("Private memory")
        
        builder = create_default_context_builder(tmp_path)
        prompt = builder.build_system_prompt(session_type="group")
        
        assert "Agents" in prompt
        assert "Private memory" not in prompt
    
    def test_add_source(self, tmp_path: Path):
        """Test adding sources dynamically."""
        (tmp_path / "custom.txt").write_text("Custom content")
        
        builder = ContextBuilder(tmp_path)
        builder.add_source(WorkspaceFileSource("custom.txt"))
        
        prompt = builder.build_system_prompt()
        
        assert "Custom content" in prompt


class TestLoadDefaultSources:
    """Tests for load_default_sources function."""
    
    def test_returns_list(self):
        """Test that load_default_sources returns a list."""
        sources = load_default_sources()
        
        assert isinstance(sources, list)
        assert len(sources) > 0
    
    def test_contains_expected_sources(self):
        """Test that default sources include expected file types."""
        sources = load_default_sources()
        
        # Check for expected file types
        filenames = []
        for source in sources:
            if isinstance(source, WorkspaceFileSource):
                filenames.append(source.filename)
        
        assert "AGENTS.md" in filenames
        assert "SOUL.md" in filenames
        assert "USER.md" in filenames
        assert "MEMORY.md" in filenames
        assert "HEARTBEAT.md" in filenames


class TestCreateDefaultContextBuilder:
    """Tests for create_default_context_builder function."""
    
    def test_returns_builder_with_sources(self, tmp_path: Path):
        """Test that create_default_context_builder returns configured builder."""
        builder = create_default_context_builder(tmp_path)
        
        assert isinstance(builder, ContextBuilder)
        assert len(builder.sources) > 0
        assert builder.workspace_dir == tmp_path


class TestSystemPromptAssembly:
    """Integration tests for system prompt assembly."""
    
    def test_full_workspace_scenario(self, tmp_path: Path):
        """Test full workspace scenario with all files."""
        # Create complete workspace structure
        (tmp_path / "AGENTS.md").write_text("# AGENTS\nAgent configuration")
        (tmp_path / "SOUL.md").write_text("# SOUL\nSoul definition")
        (tmp_path / "USER.md").write_text("# USER\nUser profile")
        (tmp_path / "TOOLS.md").write_text("# TOOLS\nTool definitions")
        (tmp_path / "IDENTITY.md").write_text("# IDENTITY\nIdentity info")
        (tmp_path / "MEMORY.md").write_text("# MEMORY\nPrivate memories")
        (tmp_path / "HEARTBEAT.md").write_text("# HEARTBEAT\nHeartbeat config")
        
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        (memory_dir / "2026-04-23.md").write_text("## 2026-04-23\nYesterday's log")
        (memory_dir / "2026-04-24.md").write_text("## 2026-04-24\nToday's log")
        
        builder = create_default_context_builder(tmp_path)
        prompt = builder.build_system_prompt(session_type="main")
        
        # Should contain all main session content
        assert "Agent configuration" in prompt
        assert "Soul definition" in prompt
        assert "User profile" in prompt
        assert "Tool definitions" in prompt
        assert "Identity info" in prompt
        assert "Private memories" in prompt
        assert "Heartbeat config" in prompt
        assert "Today's log" in prompt
        assert "Yesterday's log" in prompt
        
        # Should contain 2 daily logs
        assert prompt.count("<daily-log") == 2
    
    def test_group_session_excludes_memory(self, tmp_path: Path):
        """Test that group sessions properly exclude MEMORY.md."""
        (tmp_path / "AGENTS.md").write_text("Agents")
        (tmp_path / "MEMORY.md").write_text("SECRET: This should not be exposed")
        
        builder = create_default_context_builder(tmp_path)
        prompt = builder.build_system_prompt(session_type="group")
        
        assert "Agents" in prompt
        assert "SECRET" not in prompt
        assert "This should not be exposed" not in prompt
    
    def test_session_type_isolation(self, tmp_path: Path):
        """Test different session types produce different prompts."""
        (tmp_path / "AGENTS.md").write_text("Agents")
        (tmp_path / "MEMORY.md").write_text("Memory")
        
        builder = create_default_context_builder(tmp_path)
        
        main_prompt = builder.build_system_prompt(session_type="main")
        group_prompt = builder.build_system_prompt(session_type="group")
        isolated_prompt = builder.build_system_prompt(session_type="isolated")
        
        # All should have AGENTS.md
        assert "Agents" in main_prompt
        assert "Agents" in group_prompt
        assert "Agents" in isolated_prompt
        
        # Only main should have MEMORY.md
        assert "Memory" in main_prompt
        assert "Memory" not in group_prompt
        assert "Memory" not in isolated_prompt
