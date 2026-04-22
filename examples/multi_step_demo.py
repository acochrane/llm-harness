#!/usr/bin/env python3
"""
Multi-Step Task Chaining Demo

This script demonstrates the new multi-step chaining capabilities
of the LLM harness parser.

Run with: python3 examples/multi_step_demo.py
"""

import sys
sys.path.insert(0, '.')

from core.parser import ToolCallParser
from rich.console import Console

console = Console()

def demo_web_search_analysis():
    """Demonstrate web_search output analysis."""
    console.print("\n[bold cyan]=== Demo: web_search Output Analysis ===\n[/bold cyan]")
    
    parser = ToolCallParser(console)
    
    # Simulate search results with URLs
    search_output = """Search results for 'latest Python features':

1. Python 3.12 Released
   URL: https://www.python.org/downloads/release/python-3120/
   Major new features include pattern matching improvements...

2. What's New in Python 3.12
   URL: https://docs.python.org/3/whatsnew/3.12.html
   This document summarizes the changes made in Python 3.12...

3. Python 3.12 Release Notes
   URL: https://peps.python.org/pep-0693/
   PEP 693 outlines the release schedule...
"""
    
    console.print("[bold yellow]Search Output:[/bold yellow]")
    console.print(search_output)
    console.print()
    
    analysis = parser.analyze_tool_output(
        tool_name="web_search",
        tool_output=search_output,
        original_query="What are the latest features in Python 3.12?"
    )
    
    console.print(f"[bold]Sufficient:[/bold] {analysis['sufficient']}")
    console.print(f"[bold]Suggested Action:[/bold] {analysis['suggested_action']}")
    
    if analysis['followup_message']:
        console.print("\n[bold green]Synthetic Follow-up Message:[/bold green]")
        console.print(analysis['followup_message'])
        console.print()


def demo_web_search_no_results():
    """Demonstrate handling of no results."""
    console.print("\n[bold cyan]=== Demo: web_search with No Results ===\n[/bold cyan]")
    
    parser = ToolCallParser(console)
    
    search_output = """No results found for 'flying unicorns in space'"""
    
    console.print("[bold yellow]Search Output:[/bold yellow]")
    console.print(search_output)
    console.print()
    
    analysis = parser.analyze_tool_output(
        tool_name="web_search",
        tool_output=search_output,
        original_query="Tell me about flying unicorns in space"
    )
    
    console.print(f"[bold]Sufficient:[/bold] {analysis['sufficient']}")
    console.print(f"[bold]Suggested Action:[/bold] {analysis['suggested_action']}")
    
    if analysis['followup_message']:
        console.print("\n[bold red]Synthetic Follow-up Message:[/bold red]")
        console.print(analysis['followup_message'])
        console.print()


def demo_web_fetch_success():
    """Demonstrate successful web_fetch."""
    console.print("\n[bold cyan]=== Demo: Successful web_fetch ===\n[/bold cyan]")
    
    parser = ToolCallParser(console)
    
    fetch_output = """Content from https://example.com/python-features:

# Python 3.12 Features

Python 3.12 introduces several exciting new features:

1. **Pattern Matching**: Enhanced match-case statements
2. **Type Parameters**: New syntax for type parameters
3. **F-String Improvements**: More flexible f-strings
4. **Error Messages**: Improved error messages and diagnostics

These features make Python more powerful and easier to use.
"""
    
    console.print("[bold yellow]Fetch Output:[/bold yellow]")
    console.print(fetch_output)
    console.print()
    
    analysis = parser.analyze_tool_output(
        tool_name="web_fetch",
        tool_output=fetch_output,
        original_query="What are the latest features in Python 3.12?"
    )
    
    console.print(f"[bold]Sufficient:[/bold] {analysis['sufficient']}")
    console.print(f"[bold]Suggested Action:[/bold] {analysis['suggested_action']}")
    if analysis['sufficient']:
        console.print("[green]✓ Content is sufficient for answer[/green]")
    else:
        console.print("[yellow]→ Would suggest follow-up action[/yellow]")
    console.print()


def demo_bash_exec_error():
    """Demonstrate handling of bash_exec error."""
    console.print("\n[bold cyan]=== Demo: bash_exec with Error ===\n[/bold cyan]")
    
    parser = ToolCallParser(console)
    
    bash_output = """bash: python3.12: command not found"""
    
    console.print("[bold yellow]Bash Output:[/bold yellow]")
    console.print(bash_output)
    console.print()
    
    analysis = parser.analyze_tool_output(
        tool_name="bash_exec",
        tool_output=bash_output,
        original_query="Show me Python 3.12 version"
    )
    
    console.print(f"[bold]Sufficient:[/bold] {analysis['sufficient']}")
    console.print(f"[bold]Suggested Action:[/bold] {analysis['suggested_action']}")
    
    if analysis['followup_message']:
        console.print("\n[bold red]Synthetic Follow-up Message:[/bold red]")
        console.print(analysis['followup_message'])
        console.print()


def main():
    """Run all demos."""
    console.print("[bold magenta]╔════════════════════════════════════════╗[/bold magenta]")
    console.print("[bold magenta]║  Multi-Step Task Chaining Demo         ║[/bold magenta]")
    console.print("[bold magenta]╚════════════════════════════════════════╝[/bold magenta]\n")
    
    demo_web_search_analysis()
    demo_web_search_no_results()
    demo_web_fetch_success()
    demo_bash_exec_error()
    
    console.print("[bold green]✓ All demos completed![/bold green]")
    console.print("\n[dim]These demos show how the parser analyzes tool outputs[/dim]")
    console.print("[dim]and determines if follow-up actions are needed.[/dim]\n")


if __name__ == "__main__":
    main()
