#!/usr/bin/env python3
"""Test listing models from provider."""
import sys
sys.path.insert(0, '/home/lestat/.openclaw/workspace/llm-harness')

from rich.console import Console
console = Console()

# Load config
try:
    from core.config import load_config
    config = load_config()

    print("Available providers:")
    for name, provider in config.providers.items():
        print(f"  - {name}")

    # Test with ollama_granite
    provider_name = 'ollama_granite'
    if provider_name in config.providers:
        provider = config.providers[provider_name]
        print(f"\nTesting: {provider_name}")
        print(f"Type: {provider.type}")
        print(f"Base URL: {provider.baseUrl}")

        # Convert to dict (using model_dump for Pydantic V2)
        provider_dict = {
            'type': provider.type,
            'baseUrl': provider.baseUrl,
            'apiKey': provider.apiKey,
            'models': [m.model_dump() for m in provider.models]
        }

        from core.providers import OllamaProvider
        provider_instance = OllamaProvider(provider_dict)

        print("\nFetching models from provider...")
        models = provider_instance.get_available_models()

        print(f"\nFound {len(models)} models:")
        for model in models:
            print(f"  - {model['id']} ({model['name']})")
            print(f"    Context: {model['contextWindow']}, Max tokens: {model['maxTokens']}")

    else:
        print(f"\nProvider '{provider_name}' not found")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()