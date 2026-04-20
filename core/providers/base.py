"""Base provider class for LLM API integration."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class LLMResponse:
    """LLM response dataclass."""
    content: str
    model: str
    usage: Dict[str, int]
    raw_response: Any = None


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize provider.

        Args:
            config: Provider configuration dictionary
        """
        self.config = config
        self.type = config.get('type', 'unknown')
        self.base_url = config.get('baseUrl', '')
        self.api_key = config.get('apiKey', '')
        self.name = config.get('name', self.type)

    @abstractmethod
    async def generate(
        self,
        model: str,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> LLMResponse:
        """
        Generate a response from the LLM.

        Args:
            model: Model name
            messages: List of message objects (role, content)
            **kwargs: Additional parameters (temperature, max_tokens, etc.)

        Returns:
            LLMResponse containing the response and metadata
        """
        pass

    @abstractmethod
    def get_available_models(self) -> List[Dict[str, Any]]:
        """
        Get list of available models from the provider.

        Returns:
            List of model dictionaries
        """
        pass

    def get_model_config(self, model_id: str) -> Optional[Dict[str, Any]]:
        """
        Get configuration for a specific model.

        Args:
            model_id: Model identifier

        Returns:
            Model configuration dictionary or None
        """
        models = self.get_available_models()
        for model in models:
            if model.get('id') == model_id:
                return model
        return None

    async def validate(self) -> bool:
        """
        Validate provider configuration.

        Returns:
            True if configuration is valid
        """
        return bool(self.base_url)

    def get_name(self) -> str:
        """Get provider name."""
        return self.name