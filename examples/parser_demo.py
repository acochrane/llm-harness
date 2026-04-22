#!/usr/bin/env python3
"""
Example script demonstrating the LLM response parser and bash_exec tool.

This script shows:
1. How to parse tool calls from LLM responses
2. How to execute bash commands safely
3. How blocked commands are handled
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from core.parser import ToolCallParser, ToolExecutor
from tools.bash_exec import BashExecTool


async def main():
    console = Console()
    
    console.print("\n[bold blue]LLM Harness Parser & bash_exec Demo[/bold blue]\n")
    
    # Initialize components
    parser = ToolCallParser(console)
    executor = ToolExecutor(console)
    
    # Register bash_exec tool
    bash_tool = BashExecTool(console=console)
    executor.register_tool("bash_exec", bash_tool)
    
    # Example 1: Parse JSON tool call
    console.print("[yellow]Example 1: Parsing JSON tool call[/yellow]\n")
    
    llm_response = '''
I'll help you list the files in the current directory.
```json
{
    "tool": "bash_exec",
    "arguments": {
        "command": "ls -la"
    }
}
```
    '''
    
    tool_call = parser.parse_function_call(llm_response)
    if tool_call:
        console.print(f"[green]✓ Found tool call:[/green] {tool_call['tool']}")
        console.print(f"[dim]Arguments: {tool_call['arguments']}[/dim]\n")
        
        # Execute the tool
        result = await executor.execute(tool_call['tool'], tool_call['arguments'])
        console.print(f"[bold]Result:[/bold]\n{result}\n")
    
    # Example 2: Direct command execution
    console.print("[yellow]Example 2: Direct command execution[/yellow]\n")
    
    console.print("[cyan]Executing: pwd[/cyan]")
    result = await executor.execute("bash_exec", {"command": "pwd"})
    console.print(f"[bold]Result:[/bold]\n{result}\n")
    
    # Example 3: Blocked command
    console.print("[yellow]Example 3: Blocked command (safety check)[/yellow]\n")
    
    console.print("[cyan]Executing: rm -rf /[/cyan]")
    result = await executor.execute("bash_exec", {"command": "rm -rf /"})
    console.print(f"[bold]Result:[/bold]\n{result}\n")
    
    # Example 4: Complex command with timeout
    console.print("[yellow]Example 4: Complex command with custom timeout[/yellow]\n")
    
    console.print("[cyan]Executing: find . -maxdepth 2 -name '*.py' | head -5[/cyan]")
    result = await executor.execute("bash_exec", {
        "command": "find . -maxdepth 2 -name '*.py' | head -5",
        "timeout": 30
    })
    console.print(f"[bold]Result:[/bold]\n{result}\n")
    
    # Example 5: Markdown format tool call
    console.print("[yellow]Example 5: Parsing markdown tool call[/yellow]\n")
    
    markdown_response = '''
I'll run a system check:
TOOL: bash_exec
ARGS:
  command: uname -a
  timeout: 10
'''
    
    tool_call = parser.parse_function_call(markdown_response)
    if tool_call:
        console.print(f"[green]✓ Found tool call:[/green] {tool_call['tool']}")
        result = await executor.execute(tool_call['tool'], tool_call['arguments'])
        console.print(f"[bold]Result:[/bold]\n{result}\n")
    
    # Example 6: Parentheses format tool call
    console.print("[yellow]Example 6: Parsing parentheses tool call[/yellow]\n")
    
    paren_response = "I'll check the date: bash_exec(command=\"date\")"
    
    tool_call = parser.parse_function_call(paren_response)
    if tool_call:
        console.print(f"[green]✓ Found tool call:[/green] {tool_call['tool']}")
        result = await executor.execute(tool_call['tool'], tool_call['arguments'])
        console.print(f"[bold]Result:[/bold]\n{result}\n")
    
    console.print("[bold green]Demo complete![/bold green]\n")


if __name__ == "__main__":
    asyncio.run(main())
