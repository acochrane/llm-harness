"""Provider manager for handling multiple LLM providers."""
import importlib
from typing import Any, Dict, List, Optional
from pathlib import Path

from .config import Config
from .providers.base import BaseProvider


class ProviderManager:
    """Manages multiple LLM providers."""

    def __init__(self, config: Config):
        """
        Initialize provider manager.

        Args:
            config: Configuration object
        """
        self.config = config
        self._providers: Dict[str, BaseProvider] = {}
        self.load_providers()

    def load_providers(self):
        """Load all configured providers."""
        self._providers.clear()

        for provider_name, provider_config in self.config.providers.items():
            # Convert pydantic model to dict for provider initialization
            provider_dict = provider_config.model_dump()
            provider = self._create_provider(provider_name, provider_dict)
            if provider:
                self._providers[provider_name] = provider

    def _create_provider(self, name: str, config: Dict[str, Any]) -> Optional[BaseProvider]:
        """
        Create provider instance.

        Args:
            name: Provider name (e.g., 'ollama_local', 'ollama_granite')
            config: Provider configuration

        Returns:
            Provider instance or None
        """
        # Extract provider type from config (e.g., 'ollama_local' config.type='ollama')
        provider_type = config.get('type', 'unknown')

        # Map provider types to class names
        class_name_map = {
            'ollama': 'OllamaProvider',
            'openai': 'OpenAIProvider',
            'anthropic': 'AnthropicProvider',
        }

        provider_class_name = class_name_map.get(provider_type, f'{provider_type.capitalize()}Provider')

        try:
            # Import the provider module
            module = importlib.import_module(f'core.providers.{provider_type}')
            provider_class = getattr(module, provider_class_name)
            return provider_class(config)
        except ImportError as e:
            print(f"Error importing provider {provider_type}: {e}")
            return None
        except AttributeError:
            print(f"Provider class not found for {provider_type}: {provider_class_name}")
            return None
        except Exception as e:
            print(f"Error creating provider {name}: {e}")
            return None

        try:
            # Import the provider module
            module = importlib.import_module(f'core.providers.{provider_type}')
            provider_class = getattr(module, f'{provider_type.capitalize()}Provider')
            return provider_class(config)
        except ImportError as e:
            print(f"Error importing provider {provider_type}: {e}")
            return None
        except AttributeError:
            print(f"Provider class not found for {provider_type}")
            return None
        except Exception as e:
            print(f"Error creating provider {name}: {e}")
            return None

    def get_provider(self, name: str) -> Optional[BaseProvider]:
        """
        Get provider by name.

        Args:
            name: Provider name

        Returns:
            Provider instance or None
        """
        return self._providers.get(name)

    def get_all_providers(self) -> Dict[str, BaseProvider]:
        """Get all providers."""
        return self._providers

    def get_default_provider(self) -> Optional[BaseProvider]:
        """Get default provider."""
        default_model = self.config.agent.defaultModel
        if default_model and '/' in default_model:
            provider_name, model_name = default_model.split('/', 1)
            return self.get_provider(provider_name)
        elif default_model and '/' not in default_model:
            # Model string exists but is missing provider prefix
            print(f"[WARNING] Invalid default model format: '{default_model}'. Expected 'provider/model'")
        return None

    def validate_all(self) -> Dict[str, bool]:
        """Validate all providers."""
        results = {}
        for name, provider in self._providers.items():
            results[name] = provider.validate()
        return results