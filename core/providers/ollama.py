"""Ollama provider implementation using OpenAI-compatible API."""
import httpx
from typing import Any, Dict, List, Optional
from .base import BaseProvider, LLMResponse


class OllamaProvider(BaseProvider):
    """Ollama provider for local LLM serving."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Ollama provider.

        Args:
            config: Provider configuration
        """
        super().__init__(config)
        # Use host address for native endpoints (api/tags, etc.)
        # OpenAI-compatible endpoints will be constructed as base_url + /v1/...
        self.client = None

    def get_openai_endpoint(self, path: str = 'chat/completions') -> str:
        """Get OpenAI-compatible endpoint URL."""
        return f"{self.base_url}/v1/{path}"

    def get_native_endpoint(self, path: str = 'tags') -> str:
        """Get native Ollama endpoint URL."""
        return f"{self.base_url}/api/{path}"

    def get_available_models(self) -> List[Dict[str, Any]]:
        """
        Get list of available models from Ollama.

        Returns:
            List of model dictionaries with id, name, contextWindow, maxTokens
        """
        try:
            # Get models from Ollama native API
            response = httpx.get(self.get_native_endpoint('tags'), timeout=10.0)
            response.raise_for_status()

            data = response.json()
            models = data.get('models', [])

            result = []
            for model_data in models:
                model_name = model_data.get('name', '')
                details = model_data.get('details', {})

                result.append({
                    'id': model_name,
                    'name': model_name,
                    'contextWindow': details.get('parameter_size', '').split('(')[0].strip() or 4096,
                    'maxTokens': 8192,  # Default value
                    'size': model_data.get('size', 0)
                })

            return result
        except Exception as e:
            print(f"Error fetching models from Ollama: {e}")
            return []

    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific model.

        Args:
            model_name: Name of the model

        Returns:
            Model info dictionary or None
        """
        try:
            response = httpx.get(self.get_native_endpoint('show'), params={'name': model_name}, timeout=10.0)
            response.raise_for_status()

            data = response.json()

            return {
                'id': model_name,
                'name': model_name,
                'contextWindow': data.get('modelfile', {}).get('context_length', 4096),
                'maxTokens': data.get('modelfile', {}).get('max_context_length', 4096),
                'description': data.get('license', ''),
                'size': data.get('size', 0)
            }
        except Exception as e:
            print(f"Error fetching model info for {model_name}: {e}")
            return None

    async def generate(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.8,
        max_tokens: int = 4096,
        **kwargs
    ) -> LLMResponse:
        """
        Generate a response using Ollama.

        Args:
            model: Model name
            messages: List of message objects
            temperature: Sampling temperature (0.0-2.0)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters

        Returns:
            LLMResponse with the generated content
        """
        payload = {
            'model': model,
            'messages': messages,
            'temperature': temperature,
            'max_tokens': max_tokens,
            'stream': False,
            **kwargs
        }

        headers = {'Content-Type': 'application/json'}
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'

        try:
            response = httpx.post(
                self.get_openai_endpoint(),
                json=payload,
                headers=headers,
                timeout=300.0  # 5 minutes - increased for large models (122B+)
            )
            response.raise_for_status()

            data = response.json()
            choice = data.get('choices', [{}])[0]
            message = choice.get('message', {})

            # Parse usage from response
            usage = data.get('usage', {})
            if not usage:
                usage = {
                    'promptTokens': 0,
                    'completionTokens': 0,
                    'totalTokens': 0
                }

            return LLMResponse(
                content=message.get('content', ''),
                model=model,
                usage=usage,
                raw_response=data
            )

        except httpx.HTTPStatusError as e:
            raise Exception(f"HTTP error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Error generating response: {str(e)}")

    async def validate(self) -> bool:
        """Validate Ollama connection."""
        try:
            # Try to get models
            models = self.get_available_models()
            return len(models) > 0
        except Exception as e:
            print(f"Ollama validation error: {e}")
            return False