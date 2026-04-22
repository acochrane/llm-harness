#!/usr/bin/env python3
"""Test script for web_fetch argument validation fix.

This script tests that the ToolExecutor properly handles missing required arguments
for web_fetch and other tools.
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


async def test_web_fetch_missing_url():
    """Test that web_fetch properly reports missing url argument."""
    console.print("\n[bold cyan]=== Test 1: web_fetch with missing URL ===[/bold cyan]")
    
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Try to call web_fetch without the required 'url' argument
    console.print("\n[yellow]Executing: web_fetch(extract_mode='markdown') - missing 'url'[/yellow]")
    
    result = await executor.execute(
        "web_fetch",
        {"extract_mode": "markdown"}  # Missing 'url' argument
    )
    
    console.print(f"\n[bold red]Result:[/bold red]")
    console.print(result)
    
    # Check if the error message is helpful
    if "missing" in result.lower() and "url" in result.lower():
        console.print("\n[green]✓ PASS: Proper error message for missing URL[/green]")
        return True
    elif "Error:" in result:
        console.print("\n[green]✓ PASS: Error caught gracefully (message may vary)[/green]")
        return True
    else:
        console.print("\n[red]✗ FAIL: Expected error message not found[/red]")
        return False


async def test_web_fetch_with_url():
    """Test that web_fetch works when all required arguments are provided."""
    console.print("\n[bold cyan]=== Test 2: web_fetch with all required arguments ===[/bold cyan]")
    
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Call web_fetch with all required arguments (using a test URL)
    console.print("\n[yellow]Executing: web_fetch(url='https://example.com', extract_mode='markdown')[/yellow]")
    
    result = await executor.execute(
        "web_fetch",
        {"url": "https://example.com", "extract_mode": "markdown"}
    )
    
    console.print(f"\n[bold green]Result:[/bold green]")
    console.print(result)
    
    # The tool should either fetch content or report a library not installed error
    # It should NOT report a missing argument error
    if "missing" in result.lower() and "required" in result.lower():
        console.print("\n[red]✗ FAIL: Unexpectedly reported missing argument[/red]")
        return False
    else:
        console.print("\n[green]✓ PASS: Tool executed (may have library errors, but no missing arg error)[/green]")
        return True


async def test_web_search_missing_query():
    """Test that web_search properly reports missing query argument."""
    console.print("\n[bold cyan]=== Test 3: web_search with missing query ===[/bold cyan]")
    
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Try to call web_search without the required 'query' argument
    console.print("\n[yellow]Executing: web_search(count=5) - missing 'query'[/yellow]")
    
    result = await executor.execute(
        "web_search",
        {"count": 5}  # Missing 'query' argument
    )
    
    console.print(f"\n[bold red]Result:[/bold red]")
    console.print(result)
    
    # Check if the error message is helpful
    if "missing" in result.lower() and "query" in result.lower():
        console.print("\n[green]✓ PASS: Proper error message for missing query[/green]")
        return True
    elif "Error:" in result:
        console.print("\n[green]✓ PASS: Error caught gracefully (message may vary)[/green]")
        return True
    else:
        console.print("\n[red]✗ FAIL: Expected error message not found[/red]")
        return False


async def test_web_search_with_query():
    """Test that web_search works when all required arguments are provided."""
    console.print("\n[bold cyan]=== Test 4: web_search with all required arguments ===[/bold cyan]")
    
    executor = ToolExecutor(console)
    register_web_tools(executor, console)
    
    # Call web_search with all required arguments
    console.print("\n[yellow]Executing: web_search(query='test search', count=3)[/yellow]")
    
    result = await executor.execute(
        "web_search",
        {"query": "test search", "count": 3}
    )
    
    console.print(f"\n[bold green]Result:[/bold green]")
    console.print(result)
    
    # The tool should either fetch results or report a library not installed error
    # It should NOT report a missing argument error
    if "missing" in result.lower() and "required" in result.lower():
        console.print("\n[red]✗ FAIL: Unexpectedly reported missing argument[/red]")
        return False
    else:
        console.print("\n[green]✓ PASS: Tool executed (may have library errors, but no missing arg error)[/green]")
        return True


async def main():
    """Run all tests."""
    console.print("\n[bold yellow]Web Fetch Argument Validation Fix - Test Suite[/bold yellow]")
    console.print("=" * 60)
    
    results = []
    
    # Test 1: web_fetch with missing URL
    results.append(await test_web_fetch_missing_url())
    
    # Test 2: web_fetch with all arguments
    results.append(await test_web_fetch_with_url())
    
    # Test 3: web_search with missing query
    results.append(await test_web_search_missing_query())
    
    # Test 4: web_search with all arguments
    results.append(await test_web_search_with_query())
    
    # Summary
    console.print("\n" + "=" * 60)
    console.print("[bold cyan]Test Summary[/bold cyan]")
    console.print(f"Passed: {sum(results)}/{len(results)}")
    
    if all(results):
        console.print("\n[green bold]✓ All tests passed![/green bold]")
        return 0
    else:
        console.print(f"\n[yellow bold]⚠ {len(results) - sum(results)} test(s) failed[/yellow bold]")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
