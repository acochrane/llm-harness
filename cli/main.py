"""Main CLI entry point using rich with LLM integration."""
import sys
from pathlib import Path
from typing import Optional, List, Dict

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
from cli.history import get_history_manager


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

    # Render the prompt text to plain text for readline
    # We use console.render() to process the rich markup
    from rich.console import RenderableType
    from rich.segment import Segment

    # Render the prompt to segments
    rendered = console.render_str(prompt_text, style="")

    # Extract just the plain text (stripping ANSI codes)
    plain_text = "".join(
        segment.text
        for segment in rendered
        if segment.style and segment.style.bold
    )

    # Display the prompt with formatting
    console.print(prompt_text, end=': ')
    # Get user input using input() with readline support
    # This preserves history navigation
    #user_input = input("").strip()
    user_input = console.input()


    return user_input


def show_welcome():
    """Display welcome panel."""
    welcome_text = Text.from_markup(
        "[bold blue]LLM Harness[/bold blue]\n\n"
        "[green]Your AI-powered assistant with:\n"
        "  • Command execution tools\n"
        "  • File operations\n"
        "  • Memory integration\n"
        "  • Safe and secure execution[/green]"
    )
    console.print(Panel(welcome_text, title="[bold yellow]Welcome[/bold yellow]"))


def show_available_tools():
    """Show available tools."""
    try:
        config = load_config()
        table = Table(title="[bold cyan]Available Tools[/bold cyan]")

        table.add_column("Tool", style="cyan")
        table.add_column("Description", style="green")

        for tool in config.tools.enabled:
            table.add_row(tool, "Enabled tool")

        console.print(table)

    except Exception as e:
        console.print(f"[red]Error loading tools: {e}[/red]")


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
        "  [bold cyan]/exec <command>[/bold cyan]       - Execute shell command\n\n"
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


def show_status():
    """Show system status."""
    try:
        config = load_config()

        status_table = Table(title="[bold cyan]System Status[/bold cyan]")
        status_table.add_column("Component", style="cyan")
        status_table.add_column("Status", style="green")

        status_table.add_row("Configuration", "Loaded")
        status_table.add_row("Tools", str(len(config.tools.enabled)))
        status_table.add_row("Providers", str(len(config.providers)))
        status_table.add_row("Memory", "Active")

        console.print(status_table)

    except Exception as e:
        console.print(f"[red]Error loading status: {e}[/red]")


async def handle_command(input_text: str, llm_engine: Optional[LLMEngine] = None):
    """Handle user command or send LLM request."""
    input_text = input_text.strip()

    if not input_text:
        return

    # Check if it's a command (starts with /)
    if input_text.startswith('/'):
        parts = input_text[1:].split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ''

        if cmd == 'help' or cmd == '?':
            show_help()
        elif cmd == 'tools':
            show_available_tools()
        elif cmd == 'exit' or cmd == 'quit':
            console.print("\n[yellow]Goodbye![/yellow]")
            sys.exit(0)
        elif cmd == 'clear':
            console.clear()
        elif cmd == 'status':
            show_status()
        elif cmd == 'model':
            if args:
                console.print(f"[cyan]Model set to: {args}[/cyan]")
            else:
                console.print("[red]Usage: /model <model_name>[/red]")
        elif cmd == 'tool':
            if args:
                console.print(f"[cyan]Executing tool: {args}[/cyan]")
            else:
                console.print("[red]Usage: /tool <tool_name> <args...>[/red]")
        elif cmd == 'exec':
            if args:
                console.print(f"[cyan]Executing: {args}[/cyan]")
            else:
                console.print("[red]Usage: /exec <command>[/red]")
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
        # Regular message - send to LLM
        if llm_engine:
            console.print("[dim]Thinking...[/dim]")

            # Use Rich spinner to show processing state
            with console.status("[bold blue]Processing...", spinner="dots") as status:
                try:
                    # Formulate LLM request
                    messages = [
                        {"role": "system", "content": "You are a helpful AI assistant. Provide clear, concise, and accurate responses."},
                        {"role": "user", "content": input_text}
                    ]

                    # Get default model from config
                    config = load_config()
                    default_model = config.agent.defaultModel

                    # Generate response
                    response = await llm_engine.generate(default_model, messages)

                    # Replace spinner with response
                    status.stop()
                    console.print()
                    console.print(f"[bold green]AI:[/bold green] {response}")
                    console.print()

                except Exception as e:
                    status.stop()
                    console.print()
                    console.print(f"[red]Error: {e}[/red]")
                    console.print()
        else:
            console.print(f"[bold white]You:[/bold white] {input_text}")


async def main():
    """Main entry point."""
    try:
        # Load config
        config = load_config()

        # Initialize LLM engine
        from core.provider_manager import ProviderManager
        provider_manager = ProviderManager(config)
        llm_engine = LLMEngine(provider_manager)

        # Load history
        history = get_history_manager()
        history.load()

        # Register history save on exit
        atexit.register(history.save)

        # Show welcome
        show_welcome()

        console.print("\n[yellow]Type /help for available commands[/yellow]")
        console.print("[dim]Use ↑↓ arrow keys for command history[/dim]\n")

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
                await handle_command(user_input, llm_engine)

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
        sys.exit(1)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())