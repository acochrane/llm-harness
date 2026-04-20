"""Configuration management commands for CLI."""
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm, IntPrompt
import yaml
from pathlib import Path

from core.config import Config, load_config, save_config, get_default_config_path, ModelConfig, ProviderConfig


console = Console()


def config_list(session_key: Optional[str] = None):
    """List all configured providers."""
    try:
        config = load_config()
        console.print("\n[bold cyan]Available Providers[/bold cyan]\n")

        for provider_name, provider in config.providers.items():
            console.print(f"[green]• {provider_name}[/green]")
            console.print(f"  Type: {provider.type}")
            console.print(f"  Base URL: {provider.baseUrl}")
            console.print(f"  API Key: {'*' * 8 if provider.apiKey else 'Not configured'}")
            console.print(f"  Models:")
            for model in provider.models:
                console.print(f"    - {model.id} ({model.contextWindow} context, {model.maxTokens} max)")

    except FileNotFoundError:
        console.print("[red]Error: config.yaml not found[/red]")
        console.print("Please ensure config.yaml is in the working directory")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def config_models(session_key: Optional[str] = None, provider_name: Optional[str] = None):
    """List or manage models for a provider."""
    try:
        config = load_config()

        # If no provider specified, show list and ask
        if not provider_name:
            console.print("\n[bold cyan]Available Providers[/bold cyan]\n")
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Name")
            table.add_column("Type")
            table.add_column("Models")

            for name, provider in config.providers.items():
                table.add_row(name, provider.type, str(len(provider.models)))

            console.print(table)
            provider_name = Prompt.ask("\nEnter provider name to manage models")

            if provider_name not in config.providers:
                console.print(f"[red]Provider '{provider_name}' not found[/red]")
                return

        provider = config.providers[provider_name]
        console.print(f"\n[bold cyan]Models for: {provider_name}[/bold cyan]")

        # List models
        if provider.models:
            console.print("\n[bold yellow]Configured Models:[/bold yellow]")
            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Context")
            table.add_column("Max Tokens")

            for model in provider.models:
                table.add_row(model.id, model.name, str(model.contextWindow), str(model.maxTokens))

            console.print(table)
        else:
            console.print("\n[yellow]No models configured for this provider.[/yellow]")

        # Options
        console.print("\nOptions:")
        console.print("  [bold cyan]1[/bold cyan] - List models from provider")
        console.print("  [bold cyan]2[/bold cyan] - Add model from provider")
        console.print("  [bold cyan]3[/bold cyan] - Remove model")
        console.print("  [bold cyan]4[/bold cyan] - Edit model configuration")
        console.print("  [bold cyan]5[/bold cyan] - Set as default model")
        console.print("  [bold cyan]q[/bold cyan] - Back to main menu")

        choice = Prompt.ask("\nSelect option", default="q").lower()

        if choice == '1':
            # List models from provider
            from core.providers import OllamaProvider
            # Convert Pydantic models to dict for OllamaProvider (using model_dump for Pydantic V2)
            provider_dict = {
                'type': provider.type,
                'baseUrl': provider.baseUrl,
                'apiKey': provider.apiKey,
                'models': [m.model_dump() for m in provider.models]
            }
            provider_instance = OllamaProvider(provider_dict)
            models = provider_instance.get_available_models()

            if models:
                console.print(f"\n[bold green]Available Models from {provider_name}:[/bold green]\n")
                table = Table(show_header=True, header_style="bold cyan")
                table.add_column("ID")
                table.add_column("Name")
                table.add_column("Context")
                table.add_column("Max Tokens")

                for model in models:
                    table.add_row(model['id'], model['name'], str(model['contextWindow']), str(model['maxTokens']))

                console.print(table)
            else:
                console.print("\n[red]No models found on this provider.[/red]")

        elif choice == '2':
            # Add model from provider
            from core.providers import OllamaProvider
            # Convert Pydantic models to dict for OllamaProvider (using model_dump for Pydantic V2)
            provider_dict = {
                'type': provider.type,
                'baseUrl': provider.baseUrl,
                'apiKey': provider.apiKey,
                'models': [m.model_dump() for m in provider.models]
            }
            provider_instance = OllamaProvider(provider_dict)
            models = provider_instance.get_available_models()

            if not models:
                console.print("[red]No models found on this provider. Try refreshing first.[/red]")
                return

            console.print(f"\n[bold cyan]Available Models:[/bold cyan]")
            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Context")
            table.add_column("Max Tokens")

            for model in models:
                table.add_row(model['id'], model['name'], str(model['contextWindow']), str(model['maxTokens']))

            console.print(table)

            model_id = Prompt.ask("\nEnter model ID to add")

            if model_id not in [m['id'] for m in models]:
                console.print(f"[red]Model '{model_id}' not found[/red]")
                return

            model_name = Prompt.ask("Display name (leave blank to use model ID)", default=model_id)
            context_window = IntPrompt.ask("Context window", default=128000)
            max_tokens = IntPrompt.ask("Max tokens", default=8192)

            # Add to config
            if not config.providers[provider_name].models:
                config.providers[provider_name].models = []

            config.providers[provider_name].models.append(ModelConfig(
                id=model_id,
                name=model_name if model_name else model_id,
                contextWindow=context_window,
                maxTokens=max_tokens
            ))

            # Save config using centralized save function
            save_config(config, get_default_config_path())

            console.print(f"\n[green]✓ Model '{model_id}' added successfully![/green]")

        elif choice == '3':
            # Remove model
            if not provider.models:
                console.print("[red]No models to remove[/red]")
                return

            console.print("\n[bold cyan]Select Model to Remove:[/bold cyan]")
            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("ID")
            table.add_column("Name")

            for model in provider.models:
                table.add_row(model.id, model.name)

            console.print(table)

            model_id = Prompt.ask("\nEnter model ID to remove")

            for i, model in enumerate(provider.models):
                if model.id == model_id:
                    del provider.models[i]
                    console.print(f"\n[green]✓ Model '{model_id}' removed successfully![/green]")

                    # Save the config using centralized save function
                    save_config(config, get_default_config_path())
                    break
            else:
                console.print(f"[red]Model '{model_id}' not found[/red]")

        elif choice == '4':
            # Edit model
            if not provider.models:
                console.print("[red]No models to edit[/red]")
                return

            console.print("\n[bold cyan]Select Model to Edit:[/bold cyan]")
            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("ID")
            table.add_column("Name")

            for model in provider.models:
                table.add_row(model.id, model.name)

            console.print(table)

            model_id = Prompt.ask("\nEnter model ID to edit")

            for i, model in enumerate(provider.models):
                if model.id == model_id:
                    new_name = Prompt.ask("Display name", default=model.name)
                    new_contextWindow = IntPrompt.ask("Context window", default=model.contextWindow)
                    new_maxTokens = IntPrompt.ask("Max tokens", default=model.maxTokens)

                    # Reassign model to trigger Pydantic change detection
                    provider.models[i] = ModelConfig(
                        id=model_id,
                        name=new_name,
                        contextWindow=new_contextWindow,
                        maxTokens=new_maxTokens
                    )

                    console.print(f"\n[green]✓ Model '{model_id}' updated successfully![/green]")

                    # Save the config using centralized save function
                    save_config(config, get_default_config_path())
                    break
            else:
                console.print(f"[red]Model '{model_id}' not found[/red]")

        elif choice == '5':
            # Set model as default
            if not provider.models:
                console.print("[red]No models to set as default[/red]")
                return

            console.print("\n[bold cyan]Select Model to Set as Default:[/bold cyan]")
            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("ID")
            table.add_column("Name")

            for model in provider.models:
                table.add_row(model.id, model.name)

            console.print(table)

            model_id = Prompt.ask("\nEnter model ID to set as default")

            # Verify model exists
            model_found = any(m.id == model_id for m in provider.models)
            if not model_found:
                console.print(f"[red]Model '{model_id}' not found[/red]")
                return

            # Update default model in config
            default_model_str = f"{provider_name}/{model_id}"
            config.agent.defaultModel = default_model_str

            # Save the config
            save_config(config, get_default_config_path())

            console.print(f"\n[green]✓ Default model set to '{default_model_str}'![/green]")

        elif choice == 'q':
            return

    except FileNotFoundError:
        console.print("[red]Error: config.yaml not found[/red]")
        console.print("Please ensure config.yaml is in the working directory")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def config_add(session_key: Optional[str] = None):
    """Add a new provider configuration."""
    console.print("\n[bold cyan]Add New Provider[/bold cyan]\n")

    provider_type = Prompt.ask("Provider type (e.g., ollama, openai)", default="ollama").lower()
    provider_name = Prompt.ask("Provider name (unique identifier)", default=f"{provider_type}_provider")
    base_url = Prompt.ask("Base URL (e.g., http://localhost:11434)")

    # API key (optional for local Ollama)
    api_key = Prompt.ask("API key (optional, press Enter to skip)", default="").strip()
    if not api_key:
        api_key = None

    # Add models
    console.print("\n[bold cyan]Configure Models[/bold cyan]")
    models = []
    while Confirm.ask("Add another model?"):
        model_id = Prompt.ask("Model ID (e.g., glm-4.7-flash)")
        model_name = Prompt.ask("Model name (display name)", default=model_id)
        context_window = IntPrompt.ask("Context window", default=128000)
        max_tokens = IntPrompt.ask("Max tokens", default=8192)

        models.append(ModelConfig(
            id=model_id,
            name=model_name,
            contextWindow=context_window,
            maxTokens=max_tokens
        ))

    # Save to config
    try:
        config = load_config()
        
        # Create ProviderConfig object properly
        provider_config = ProviderConfig(
            type=provider_type,
            baseUrl=base_url,
            apiKey=api_key or "",
            models=models
        )
        
        config.providers[provider_name] = provider_config

        # Save config using centralized save function
        save_config(config, get_default_config_path())

        console.print(f"\n[green]✓ Provider '{provider_name}' added successfully![/green]")

    except Exception as e:
        console.print(f"[red]Error saving config: {e}[/red]")


def config_edit(session_key: Optional[str] = None):
    """Edit an existing provider configuration."""
    try:
        config = load_config()

        # List providers
        console.print("\n[bold cyan]Select Provider to Edit[/bold cyan]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Name")
        table.add_column("Type")
        table.add_column("Base URL")

        for name, provider in config.providers.items():
            table.add_row(name, provider.type, provider.baseUrl)

        console.print(table)

        provider_name = Prompt.ask("\nEnter provider name to edit")

        if provider_name not in config.providers:
            console.print(f"[red]Provider '{provider_name}' not found[/red]")
            return

        provider = config.providers[provider_name]

        console.print(f"\n[bold cyan]Editing: {provider_name}[/bold cyan]")
        console.print(f"Current type: {provider.type}")
        console.print(f"Current base URL: {provider.baseUrl}")

        new_type = Prompt.ask("New type (leave blank to keep)", default=provider.type).lower()
        new_base_url = Prompt.ask("New base URL (leave blank to keep)", default=provider.baseUrl)
        new_api_key_input = Prompt.ask("New API key (leave blank to keep)", default=provider.apiKey or '').strip()

        # Update config
        if new_type:
            provider.type = new_type
        if new_base_url:
            provider.baseUrl = new_base_url
        # Only update API key if user explicitly provides a new one
        # If they press enter with empty input, keep the existing value
        if new_api_key_input:
            provider.apiKey = new_api_key_input

        # Save config using centralized save function
        save_config(config, get_default_config_path())

        console.print(f"\n[green]✓ Provider '{provider_name}' updated successfully![/green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def config_remove(session_key: Optional[str] = None):
    """Remove a provider configuration."""
    try:
        config = load_config()

        console.print("\n[bold cyan]Select Provider to Remove[/bold cyan]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Name")
        table.add_column("Type")

        for name in config.providers.keys():
            table.add_row(name)

        console.print(table)

        provider_name = Prompt.ask("\nEnter provider name to remove")

        if provider_name not in config.providers:
            console.print(f"[red]Provider '{provider_name}' not found[/red]")
            return

        if Confirm.ask(f"\nAre you sure you want to remove '{provider_name}'?"):
            del config.providers[provider_name]

            # Update agent default model if needed
            if provider_name in config.agent.defaultModel.split('/')[0]:
                config.agent.defaultModel = ""

            # Save config using centralized save function
            save_config(config, get_default_config_path())

            console.print(f"\n[green]✓ Provider '{provider_name}' removed successfully![/green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def config_set_default(session_key: Optional[str] = None):
    """Set the default provider and model."""
    try:
        config = load_config()

        console.print("\n[bold cyan]Available Provider/Model Combinations[/bold cyan]")
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Provider")
        table.add_column("Model")

        for provider_name, provider in config.providers.items():
            for model in provider.models:
                table.add_row(f"{provider_name}/{model.id}", model.name)

        console.print(table)

        choice = Prompt.ask("\nEnter provider/model (e.g., ollama_local/glm-4.7-flash)")

        # Update default model
        config.agent.defaultModel = choice

        # Save config using centralized save function
        save_config(config, get_default_config_path())

        console.print(f"\n[green]✓ Default model set to '{choice}'![/green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def show_config_help():
    """Show configuration help."""
    help_text = """
Configuration Commands:
- /config list           - List all providers
- /config models         - Manage provider models
- /config add            - Add a new provider
- /config edit           - Edit an existing provider
- /config remove         - Remove a provider
- /config set-default    - Set default provider/model
- /config               - Show this help
    """
    console.print(Panel(help_text, title="Configuration Help"))