#!/usr/bin/env python3
"""Integration tests for web tools.

These tests verify the web_search and web_fetch tools work correctly
with the tool executor framework.
"""

import pytest
import asyncio
import sys
import os

# Add the llm-harness directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rich.console import Console
from core.parser import ToolExecutor
from tools.web_tools import (
    WebSearchTool,
    WebFetchTool,
    create_web_search_tool,
    create_web_fetch_tool,
    register_web_tools
)


class TestWebSearchTool:
    """Tests for WebSearchTool."""

    def test_web_search_tool_creation(self):
        """Test that WebSearchTool can be created."""
        console = Console()
        tool = WebSearchTool(console=console)
        
        assert tool.name == "web_search"
        assert "Search the web" in tool.description
        assert tool.auth_required is False
        assert tool.approval_required is False

    def test_create_web_search_tool_factory(self):
        """Test the factory function."""
        console = Console()
        tool = create_web_search_tool(console)
        
        assert isinstance(tool, WebSearchTool)
        assert tool.console is console

    @pytest.mark.asyncio
    async def test_web_search_execute(self):
        """Test web_search execution with mock data."""
        tool = WebSearchTool()
        
        result = await tool.execute(query="test query", count=3)
        
        assert result is not None
        assert "test query" in result
        # Mock results should contain "Mock" marker
        assert "Mock" in result or "results" in result.lower()

    @pytest.mark.asyncio
    async def test_web_search_default_count(self):
        """Test web_search with default count."""
        tool = WebSearchTool()
        
        result = await tool.execute(query="test")
        
        assert result is not None

    @pytest.mark.asyncio
    async def test_web_search_with_region(self):
        """Test web_search with region parameter."""
        tool = WebSearchTool()
        
        result = await tool.execute(
            query="test",
            region="us-en",
            safe_search="moderate"
        )
        
        assert result is not None


class TestWebFetchTool:
    """Tests for WebFetchTool."""

    def test_web_fetch_tool_creation(self):
        """Test that WebFetchTool can be created."""
        console = Console()
        tool = WebFetchTool(console=console)
        
        assert tool.name == "web_fetch"
        assert "Fetch and extract" in tool.description
        assert tool.auth_required is False
        assert tool.approval_required is False

    def test_create_web_fetch_tool_factory(self):
        """Test the factory function."""
        console = Console()
        tool = create_web_fetch_tool(console)
        
        assert isinstance(tool, WebFetchTool)
        assert tool.console is console

    @pytest.mark.asyncio
    async def test_web_fetch_execute(self):
        """Test web_fetch execution with mock data."""
        tool = WebFetchTool()
        
        result = await tool.execute(url="https://example.com")
        
        assert result is not None
        assert "https://example.com" in result
        # Mock content should contain "Mock" marker
        assert "Mock" in result or "content" in result.lower()

    @pytest.mark.asyncio
    async def test_web_fetch_with_extract_mode(self):
        """Test web_fetch with different extract modes."""
        tool = WebFetchTool()
        
        # Test markdown mode (default)
        result_md = await tool.execute(
            url="https://example.com",
            extract_mode="markdown"
        )
        assert result_md is not None
        
        # Test text mode
        result_text = await tool.execute(
            url="https://example.com",
            extract_mode="text"
        )
        assert result_text is not None

    @pytest.mark.asyncio
    async def test_web_fetch_with_max_chars(self):
        """Test web_fetch with max_chars parameter."""
        tool = WebFetchTool()
        
        result = await tool.execute(
            url="https://example.com",
            max_chars=100
        )
        
        assert result is not None


class TestWebToolsRegistration:
    """Tests for web tools registration with ToolExecutor."""

    def test_register_web_tools(self):
        """Test that web tools can be registered."""
        console = Console()
        executor = ToolExecutor(console)
        
        search_tool, fetch_tool = register_web_tools(executor, console)
        
        available = executor.get_available_tools()
        assert "web_search" in available
        assert "web_fetch" in available
        assert isinstance(search_tool, WebSearchTool)
        assert isinstance(fetch_tool, WebFetchTool)

    @pytest.mark.asyncio
    async def test_web_search_via_executor(self):
        """Test web_search execution via ToolExecutor."""
        console = Console()
        executor = ToolExecutor(console)
        register_web_tools(executor, console)
        
        result = await executor.execute(
            "web_search",
            {"query": "test query via executor", "count": 2}
        )
        
        assert result is not None
        assert "test query via executor" in result

    @pytest.mark.asyncio
    async def test_web_fetch_via_executor(self):
        """Test web_fetch execution via ToolExecutor."""
        console = Console()
        executor = ToolExecutor(console)
        register_web_tools(executor, console)
        
        result = await executor.execute(
            "web_fetch",
            {"url": "https://test.example.com"}
        )
        
        assert result is not None

    @pytest.mark.asyncio
    async def test_all_tools_registered(self):
        """Test that all web tools are registered together."""
        console = Console()
        executor = ToolExecutor(console)
        
        # Register web tools
        register_web_tools(executor, console)
        
        # Also register bash_exec for completeness
        from tools.bash_exec import BashExecTool
        bash_tool = BashExecTool(console=console)
        executor.register_tool("bash_exec", bash_tool)
        
        available = executor.get_available_tools()
        assert "web_search" in available
        assert "web_fetch" in available
        assert "bash_exec" in available
        assert len(available) == 3


class TestWebToolsIntegration:
    """Integration tests for the full web tools pipeline."""

    @pytest.mark.asyncio
    async def test_full_pipeline_search_and_fetch(self):
        """Test the full pipeline: search -> extract URL -> fetch."""
        console = Console()
        executor = ToolExecutor(console)
        register_web_tools(executor, console)
        
        # Step 1: Search
        search_result = await executor.execute(
            "web_search",
            {"query": "integration test", "count": 3}
        )
        assert search_result is not None
        assert "integration test" in search_result
        
        # Step 2: Extract URL (for mock, we use a test URL)
        import re
        url_pattern = r'URL:\s*(https?://[^\s]+)'
        url_match = re.search(url_pattern, search_result)
        
        if url_match:
            url = url_match.group(1)
        else:
            # Use mock URL
            url = "https://example.com"
        
        # Step 3: Fetch
        fetch_result = await executor.execute(
            "web_fetch",
            {"url": url}
        )
        assert fetch_result is not None


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
