"""LLM engine for handling generation requests."""
from typing import List, Dict, Optional
from .provider_manager import ProviderManager


class LLMEngine:
    """Main LLM generation engine."""

    def __init__(self, provider_manager: ProviderManager):
        """
        Initialize LLM engine.

        Args:
            provider_manager: Provider manager instance
        """
        self.provider_manager = provider_manager

    async def generate(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.8,
        max_tokens: int = 4096,
        **kwargs
    ) -> str:
        """
        Generate a response.

        Args:
            model: Model identifier (e.g., "ollama_local/glm-4.7-flash")
            messages: List of messages
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            **kwargs: Additional parameters

        Returns:
            Generated text
        """
        # Parse provider and model
        if not model or '/' not in model:
            raise ValueError(
                f"Invalid model format: '{model}'. "
                "Model must be in format 'provider/model' (e.g., 'ollama_local/glm-4.7-flash')"
            )
        provider_name, model_name = model.split('/', 1)
        provider = self.provider_manager.get_provider(provider_name)

        if not provider:
            raise ValueError(f"Provider '{provider_name}' not found")

        # Get response
        response = await provider.generate(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )

        return response.content

    def list_models(self) -> Dict[str, List[str]]:
        """
        List all available models across providers.

        Returns:
            Dictionary mapping provider names to model lists
        """
        models = {}
        for provider_name, provider in self.provider_manager.get_all_providers().items():
            available = provider.get_available_models()
            models[provider_name] = [m['id'] for m in available]
        return models