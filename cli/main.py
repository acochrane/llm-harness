"""Main CLI entry point using rich with LLM integration and tool execution."""
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
import asyncio

from rich.console import Console
from rich.panel import Panel
from rich.spinner import Spinner
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt
from rich.status import Status
import yaml
import atexit
import readline

from core.config import load_config
from core.llm_engine import LLMEngine
from core.parser import ToolCallParser, ToolExecutor
from core.context import create_default_context_builder, ContextBuilder
from cli.history import get_history_manager
from tools.bash_exec import BashExecTool


# Initialize console
console = Console()


def setup_readline():
    """Configure readline for better history navigation."""
    try:
        # Set editing mode to vi for better keyboard shortcuts
        readline.parse_and_bind("set editing-mode emacs")
        # Ignore case for tab completion
        readline.parse_and_bind("set completion-ignore-case on")
        # Don't save duplicates in memory
        readline.set_history_length(1000)
    except Exception:
        # Readline might not be available in all environments
        pass


def prompt_with_rich(prompt_text: str, console: Console = None) -> str:
    """
    Display a rich-formatted prompt and get user input with readline support.

    This function renders the prompt with rich formatting and then uses input()
    for user input, ensuring readline integration and proper history navigation.

    Args:
        prompt_text: Rich markup string for the prompt (e.g., "[bold blue]Hello[/bold blue]")
        console: Rich console instance

    Returns:
        User input string (stripped of whitespace)
    """
    if console is None:
        console = Console()

    # Display the prompt with formatting
    console.print(prompt_text, end=': ')
    # Get user input using input() with readline support
    # This preserves history navigation
    user_input = console.input()

    return user_input


def show_welcome():
    """Display welcome panel."""
    welcome_text = Text.from_markup(
        "[bold blue]LLM Harness[/bold blue]\n\n"
        "[green]Your AI-powered assistant with:\n"
        "  • Command execution tools (bash_exec)\n"
        "  • Web search and content fetching (web_search, web_fetch)\n"
        "  • File operations\n"
        "  • Memory integration\n"
        "  • Structured tool call parsing\n"
        "  • Safe and secure execution[/green]"
    )
    console.print(Panel(welcome_text, title="[bold yellow]Welcome[/bold yellow]"))


def show_available_tools(tool_executor: ToolExecutor):
    """Show available tools."""
    table = Table(title="[bold cyan]Available Tools[/bold cyan]")
    table.add_column("Tool", style="cyan")
    table.add_column("Description", style="green")

    available = tool_executor.get_available_tools()
    if not available:
        table.add_row("(no tools registered)", "")
    else:
        for tool_name in available:
            table.add_row(tool_name, "Registered and ready")

    console.print(table)


def show_help():
    """Show help panel."""
    help_text = Text.from_markup(
        "[bold yellow]Commands:[/bold yellow]\n"
        "  [bold cyan]/help[/bold cyan]           - Show this help\n"
        "  [bold cyan]/tools[/bold cyan]          - List available tools\n"
        "  [bold cyan]/exit[/bold cyan]           - Exit the application\n"
        "  [bold cyan]/clear[/bold cyan]          - Clear the screen\n\n"
        "[bold yellow]Tool Usage:[/bold yellow]\n"
        "  [bold cyan]/tool <name> <args...>[/bold cyan] - Execute a tool\n"
        "  [bold cyan]/model <name>[/bold cyan]         - Set active model\n"
        "  [bold cyan]/mem <query>[/bold cyan]          - Search memory\n"
        "  [bold cyan]/exec <command>[/bold cyan]       - Execute shell command\n"
        "  [bold cyan]/parse <response>[/bold cyan]     - Parse LLM response for tool calls\n\n"
        "[bold yellow]Config Commands:[/bold yellow]\n"
        "  [bold cyan]/config[/bold cyan]         - Show config help\n"
        "  [bold cyan]/config list[/bold cyan]    - List all providers\n"
        "  [bold cyan]/config models[/bold cyan]  - Manage provider models\n"
        "  [bold cyan]/config add[/bold cyan]     - Add new provider\n"
        "  [bold cyan]/config edit[/bold cyan]    - Edit provider\n"
        "  [bold cyan]/config remove[/bold cyan]  - Remove provider\n"
        "  [bold cyan]/config set-default[/bold cyan] - Set default provider/model"
    )
    console.print(Panel(help_text, title="[bold yellow]Help[/bold yellow]"))


def show_status(tool_executor: ToolExecutor):
    """Show system status."""
    status_table = Table(title="[bold cyan]System Status[/bold cyan]")
    status_table.add_column("Component", style="cyan")
    status_table.add_column("Status", style="green")

    status_table.add_row("Configuration", "Loaded")
    status_table.add_row("Tools", str(len(tool_executor.get_available_tools())))
    status_table.add_row("Memory", "Active")

    console.print(status_table)


def init_tools() -> ToolExecutor:
    """Initialize and register all available tools."""
    executor = ToolExecutor(console)

    # Register bash_exec tool
    bash_tool = BashExecTool(
        allowed_commands=[],  # Empty = allow all non-blocked
        timeout=30,
        console=console
    )
    executor.register_tool("bash_exec", bash_tool)

    # Register web tools (web_search and web_fetch)
    from tools.web_tools import register_web_tools
    register_web_tools(executor, console)

    # Additional tools can be registered here
    # from tools.base import FileOpsTool
    # file_tool = FileOpsTool()
    # executor.register_tool("file_ops", file_tool)

    return executor


def parse_tool_arguments(args_str: str) -> Dict[str, Any]:
    """
    Parse tool arguments from command string.

    Supports formats:
    - tool_name(arg1=value1, arg2="value with spaces")
    - tool_name key1=value1 key2="value with spaces"
    """
    args = {}

    # Try to parse as key=value pairs
    import re

    # Pattern for key="value with spaces" or key=value
    pattern = r'(\w+)=("([^"]*)"|\'([^\']*)\'|(\S+))'
    matches = re.findall(pattern, args_str)

    for match in matches:
        key = match[0]
        # Value is in group 2, 3, 4, or 5 depending on quoting
        value = match[2] or match[3] or match[4]
        args[key] = value

    return args


async def execute_tool_command(tool_name: str, args_str: str, tool_executor: ToolExecutor):
    """Execute a tool command."""
    # Parse arguments
    args = parse_tool_arguments(args_str)

    console.print(f"[blue]⚡[/blue] Executing tool: {tool_name}")
    if args:
        console.print(f"[dim]Arguments: {args}[/dim]")

    # Execute the tool
    result = await tool_executor.execute(tool_name, args)

    console.print(f"\n[bold green]Result:[/bold green]")
    console.print(result)
    console.print()


async def parse_and_execute_llm_response(response: str, tool_executor: ToolExecutor, original_query: str = None, conversation_history: List[Dict[str, str]] = None) -> Tuple[bool, Optional[str], Optional[List[Dict[str, str]]]]:
    """
    Parse an LLM response for tool calls and execute them with multi-step chaining support.

    This is the main integration point for structured tool output.
    
    Returns:
        Tuple of (parsed_successfully, tool_result, synthetic_message)
        - parsed_successfully: True if a tool call was found and executed
        - tool_result: The result of tool execution (or error message)
        - synthetic_message: If further action is needed, a message to send back to LLM
    """
    parser = ToolCallParser(console)

    console.print("[yellow]🔍 Parsing LLM response for tool calls...[/yellow]")

    tool_call = parser.parse_function_call(response)

    if tool_call:
        console.print(f"[green]✓[/green] Found tool call: {tool_call['tool']}")
        console.print(f"[dim]Arguments: {tool_call.get('arguments', {})}[/dim]")

        # Execute the tool
        result = await tool_executor.execute(
            tool_call['tool'],
            tool_call.get('arguments', {})
        )

        console.print(f"\n[bold green]Tool Execution Result:[/bold green]")
        console.print(result)
        
        # Check if we need to chain to another action
        if original_query:
            synthetic_msg = parser.create_synthetic_message(
                tool_call['tool'],
                result,
                original_query
            )
            if synthetic_msg:
                console.print(f"\n[yellow]⚡[/yellow] Output requires follow-up action")
                console.print(f"[dim]Suggested action: {parser.analyze_tool_output(tool_call['tool'], result, original_query).get('suggested_action', 'Continue analysis')}[/dim]")
                return True, result, synthetic_msg
        
        return True, result, None
    else:
        console.print("[red]✗[/red] No tool call found in response")
        console.print("Raw response:")
        console.print(response)
        return False, None, None


async def handle_command(input_text: str, llm_engine: Optional[LLMEngine] = None, tool_executor: Optional[ToolExecutor] = None, config: Optional[Any] = None, context_builder: Optional[ContextBuilder] = None):
    """Handle user command or send LLM request with multi-step chaining support."""
    input_text = input_text.strip()

    if not input_text:
        return

    # Check if it's a command (starts with /)
    if input_text.startswith('/'):
        parts = input_text[1:].split(maxsplit=1)
        console.print(input_text)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ''

        if cmd == 'help' or cmd == '?':
            show_help()
        elif cmd == 'tools':
            if tool_executor:
                show_available_tools(tool_executor)
            else:
                console.print("[red]Tool executor not initialized[/red]")
        elif cmd == 'exit' or cmd == 'quit':
            console.print("\n[yellow]Goodbye![/yellow]")
            sys.exit(0)
        elif cmd == 'clear':
            console.clear()
        elif cmd == 'status':
            if tool_executor:
                show_status(tool_executor)
            else:
                show_status(ToolExecutor())
        elif cmd == 'model':
            if args:
                console.print(f"[cyan]Model set to: {args}[/cyan]")
            else:
                console.print("[red]Usage: /model <model_name>[/red]")
        elif cmd == 'tool':
            if not tool_executor:
                console.print("[red]Tool executor not initialized[/red]")
                return

            if args:
                # Parse tool name and arguments
                tool_parts = args.split(maxsplit=1)
                tool_name = tool_parts[0]
                tool_args = tool_parts[1] if len(tool_parts) > 1 else ''
                await execute_tool_command(tool_name, tool_args, tool_executor)
            else:
                console.print("[red]Usage: /tool <tool_name> [arguments...][/red]")
        elif cmd == 'exec':
            # Direct command execution via bash_exec
            if not tool_executor:
                console.print("[red]Tool executor not initialized[/red]")
                return

            if args:
                console.print(f"[blue]⚡[/blue] Executing: {args}")
                result = await tool_executor.execute("bash_exec", {"command": args})
                console.print(f"\n[bold green]Result:[/bold green]")
                console.print(result)
            else:
                console.print("[red]Usage: /exec <command>[/red]")
        elif cmd == 'parse':
            # Parse LLM response for tool calls
            if not args:
                console.print("[red]Usage: /parse <llm_response>[/red]")
                return

            if not tool_executor:
                console.print("[red]Tool executor not initialized[/red]")
                return

            # For /parse command, we don't have an original query, so pass None
            parsed, result, synthetic = await parse_and_execute_llm_response(args, tool_executor, original_query=None)
            if synthetic:
                console.print(f"\n[yellow]⚡ Synthetic follow-up message generated:[/yellow]")
                console.print(synthetic['content'])

        elif cmd == 'mem':
            if args:
                console.print(f"[cyan]Searching memory: {args}[/cyan]")
            else:
                console.print("[red]Usage: /mem <query>[/red]")
        elif cmd == 'config':
            if not args:
                console.print("[red]Usage: /config [list|add|edit|remove|set-default|help][/red]")
            elif args == 'list':
                from cli.config_commands import config_list
                config_list()
            elif args == 'models':
                from cli.config_commands import config_models
                config_models()
            elif args == 'add':
                from cli.config_commands import config_add
                config_add()
            elif args == 'edit':
                from cli.config_commands import config_edit
                config_edit()
            elif args == 'remove':
                from cli.config_commands import config_remove
                config_remove()
            elif args == 'set-default':
                from cli.config_commands import config_set_default
                config_set_default()
            elif args == 'help':
                from cli.config_commands import show_config_help
                show_config_help()
            else:
                console.print(f"[red]Unknown config subcommand: {args}[/red]")
        else:
            console.print(f"[red]Unknown command: {cmd}[/red]")
    else:
        # Regular message - send to LLM with multi-step chaining support
        if llm_engine:
            console.print("[dim]Thinking...[/dim]")

            # Use Rich spinner to show processing state
            with console.status("[bold blue]Processing...", spinner="dots") as status:
                try:
                    # Store the original query for multi-step chaining
                    original_query = input_text
                    
                    # Initialize conversation history with the original message
                    # Build system prompt using context builder (or fallback to old function)
                    if context_builder:
                        system_prompt = context_builder.build_system_prompt(session_type="main")
                    else:
                        system_prompt = get_enhanced_system_prompt()
                    
                    conversation_history = [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": original_query}
                    ]

                    # Maximum chaining iterations to prevent infinite loops
                    max_iterations = 5
                    iteration = 0
                    
                    while iteration < max_iterations:
                        iteration += 1
                        
                        if iteration > 1:
                            console.print(f"\n[cyan]🔄 Step {iteration}: Processing follow-up...[/cyan]")

                        # Generate response
                        response = await llm_engine.generate(
                            config.agent.defaultModel,
                            conversation_history
                        )

                        status.stop()
                        console.print()

                        # Try to parse tool call from response
                        if tool_executor:
                            parsed, tool_result, synthetic_msg = await parse_and_execute_llm_response(
                                response, 
                                tool_executor, 
                                original_query=original_query,
                                conversation_history=conversation_history
                            )
                            
                            if not parsed:
                                # No tool call found, show the response and exit loop
                                console.print(f"[bold green]AI:[/bold green] {response}")
                                break
                            elif synthetic_msg:
                                # Add the LLM's tool call response to history
                                conversation_history.append({"role": "assistant", "content": response})
                                # Add the synthetic follow-up message
                                conversation_history.append(synthetic_msg)
                                status.start()
                                continue  # Continue to next iteration
                            else:
                                # Tool executed but no follow-up needed, show result
                                console.print(f"\n[bold green]Final Result:[/bold green]")
                                console.print(tool_result)
                                break
                        else:
                            console.print(f"[bold green]AI:[/bold green] {response}")
                            break

                    console.print()

                except Exception as e:
                    status.stop()
                    console.print()
                    console.print(f"[red]Error: {e}[/red]")
                    console.print()
        else:
            console.print(f"[bold white]You:[/bold white] {input_text}")


def get_enhanced_system_prompt() -> str:
    """
    Get the enhanced system prompt that guides the LLM on multi-step task chaining.
    
    This prompt instructs the LLM to:
    1. Use tools when appropriate
    2. Analyze tool outputs
    3. Chain multiple tool calls when needed
    4. Provide comprehensive answers
    """
    return """You are a helpful AI assistant with access to tools. When you need to execute a tool, respond with a JSON-formatted tool call:

```json
{
    "tool": "tool_name",
    "arguments": {
        "arg1": "value1",
        "arg2": "value2"
    }
}
```

Available tools:
- bash_exec: Execute shell commands. Usage: bash_exec(command="your command here")
- web_search: Search the web using DuckDuckGo. Returns titles, URLs, and snippets. Usage: web_search(query="your search query", count=5)
- web_fetch: Fetch and extract content from a URL. Usage: web_fetch(url="https://example.com", extract_mode="markdown")

## Multi-Step Task Chaining

When you perform a tool action, you will receive the output and may be asked to continue. Follow these guidelines:

### After web_search:
1. Analyze the search results carefully
2. If the snippets contain sufficient information to answer the query, provide a comprehensive answer
3. If the snippets suggest that more detail is needed, identify the most relevant URL and use web_fetch to get the full content
4. After fetching, synthesize the information and provide a complete answer

### After web_fetch:
1. Analyze the fetched content
2. If you still need more information, you may perform additional searches or fetches
3. Otherwise, provide a comprehensive answer based on the fetched content

### After bash_exec:
1. Analyze the command output
2. If the output indicates an error, consider correcting the command or trying an alternative
3. If successful, interpret the results and provide a meaningful answer

## Self-Correction Rules

- If a tool returns an error or unexpected output, don't just report the error - analyze it and try a different approach
- If initial results are insufficient, chain to additional tool calls rather than giving up
- Always try to provide the most complete and helpful answer possible
- If you've tried multiple approaches and still can't find sufficient information, explain what you tried and why you couldn't answer

For regular responses (no tool needed), just provide a helpful answer.
"""


async def main():
    """Main entry point."""
    try:
        # Load config
        config = load_config()

        # Initialize LLM engine
        from core.provider_manager import ProviderManager
        provider_manager = ProviderManager(config)
        llm_engine = LLMEngine(provider_manager)

        # Initialize tools
        tool_executor = init_tools()

        # Initialize context builder
        workspace_dir = Path(__file__).parent.parent
        context_builder = create_default_context_builder(workspace_dir)

        # Load history
        history = get_history_manager()
        history.load()

        # Register history save on exit
        atexit.register(history.save)

        # Show welcome
        show_welcome()

        console.print("\n[yellow]Type /help for available commands[/yellow]")
        console.print("[dim]Use ↑↓ arrow keys for command history[/dim]")
        console.print("[dim]Tools: /tool bash_exec command=\"ls -la\" or /exec ls -la[/dim]\n")

        # Configure readline for better history navigation
        setup_readline()

        # Interactive loop
        while True:
            try:
                # Use custom prompt function for rich-formatted prompts with readline
                user_input = prompt_with_rich("[bold blue]LLM Harness[/bold blue] ").strip()

                # Add to history
                history.add(user_input)

                # Handle command (send LLM request if not a command) - await async function
                await handle_command(user_input, llm_engine, tool_executor, config, context_builder)

            except KeyboardInterrupt:
                console.print("\n[yellow]Use /exit to quit[/yellow]")
            except EOFError:
                # Handle Ctrl+D
                console.print("\n[yellow]Goodbye![/yellow]")
                sys.exit(0)
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")

    except FileNotFoundError:
        console.print("[red]Error: config.yaml not found[/red]")
        console.print("Please ensure config.yaml is in the working directory")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
