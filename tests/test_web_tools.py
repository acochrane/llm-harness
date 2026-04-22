#!/usr/bin/env python3
"""Test script for web tools integration.

This script tests the full pipeline:
1. Call web_search for "weather in albuquerque"
2. Extract the most relevant URL from the search results
3. Call web_fetch on that URL and print the extracted content
"""

import asyncio
import sys
import os

# Add the llm-harness directory to the path
llm_harness_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, llm_harness_path)

from rich.console import Console
from core.parser import ToolExecutor
from tools.web_tools import register_web_tools

console = Console()


async def test_web_search():
    """Test web_search tool."""
    console.print("\n[bold cyan]=== Testing web_search ===[/bold cyan]")
    
    # Create executor and register web tools
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Test web_search
    console.print("\n[yellow]Executing: web_search(query='weather in albuquerque', count=5)[/yellow]")
    
    result = await executor.execute(
        "web_search",
        {"query": "weather in albuquerque", "count": 5}
    )
    
    console.print(f"\n[bold green]Result:[/bold green]")
    console.print(result)
    
    return result


async def extract_first_url(search_result: str) -> str:
    """Extract the first URL from search results."""
    import re
    
    # Look for URL pattern in the result
    url_pattern = r'URL:\s*(https?://[^\s]+)'
    match = re.search(url_pattern, search_result)
    
    if match:
        url = match.group(1)
        console.print(f"\n[blue]Extracted URL:[/blue] {url}")
        return url
    
    # For mock results, return a test URL
    if "Mock" in search_result:
        test_url = "https://example.com"
        console.print(f"\n[blue][Mock] Using test URL:[/blue] {test_url}")
        return test_url
    
    console.print("[red]No URL found in search results[/red]")
    return None


async def test_web_fetch(url: str):
    """Test web_fetch tool."""
    if not url:
        console.print("[red]Skipping web_fetch test - no URL extracted[/red]")
        return None
    
    console.print("\n[bold cyan]=== Testing web_fetch ===[/bold cyan]")
    
    # Create executor and register web tools
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Test web_fetch
    console.print(f"\n[yellow]Executing: web_fetch(url='{url}', extract_mode='markdown')[/yellow]")
    
    result = await executor.execute(
        "web_fetch",
        {"url": url, "extract_mode": "markdown"}
    )
    
    console.print(f"\n[bold green]Result:[/bold green]")
    console.print(result)
    
    return result


async def test_available_tools():
    """Test that all tools are registered."""
    console.print("\n[bold cyan]=== Testing Tool Registration ===[/bold cyan]")
    
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Also register bash_exec for completeness
    from tools.bash_exec import BashExecTool
    bash_tool = BashExecTool(console=console)
    executor.register_tool("bash_exec", bash_tool)
    
    available_tools = executor.get_available_tools()
    console.print(f"\n[green]Available tools:[/green] {available_tools}")
    
    # Verify web tools are registered
    assert "web_search" in available_tools, "web_search not registered"
    assert "web_fetch" in available_tools, "web_fetch not registered"
    
    console.print("\n[green]✓ All web tools registered successfully![/green]")
    return True


async def main():
    """Run all tests."""
    console.print("\n[bold yellow]Web Tools Integration Test[/bold yellow]")
    console.print("=" * 50)
    
    try:
        # Test 1: Verify tool registration
        await test_available_tools()
        
        # Test 2: Run web_search
        search_result = await test_web_search()
        
        # Test 3: Extract URL and run web_fetch
        url = await extract_first_url(search_result)
        fetch_result = await test_web_fetch(url)
        
        console.print("\n" + "=" * 50)
        console.print("[bold green]All tests completed![/bold green]")
        
    except Exception as e:
        console.print(f"\n[red]Error during testing: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
