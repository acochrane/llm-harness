"""Configuration management for LLM harness."""
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from pydantic import BaseModel, Field, ValidationError


class ModelConfig(BaseModel):
    """Model configuration."""
    id: str
    name: str
    contextWindow: int
    maxTokens: int


class ProviderConfig(BaseModel):
    """Provider configuration."""
    type: str
    baseUrl: str
    apiKey: Optional[str] = None
    models: List[ModelConfig]


class ToolAuthConfig(BaseModel):
    """Tool authorization configuration."""
    tool: str
    allowed: bool
    requireApproval: bool


class UserConfig(BaseModel):
    """User configuration."""
    name: str
    role: str


class AuthConfig(BaseModel):
    """Authorization configuration."""
    tools: List[ToolAuthConfig]
    users: List[UserConfig]


class MemoryConfig(BaseModel):
    """Memory configuration."""
    providers: List[Dict[str, Any]]
    contextLength: int
    autoMine: bool


class ToolConfig(BaseModel):
    """Tool configuration."""
    enabled: List[str]


class CLIConfig(BaseModel):
    """CLI configuration."""
    theme: str
    interactive: bool
    autoSaveHistory: bool


class AgentConfig(BaseModel):
    """Agent configuration."""
    defaultModel: str
    models: Dict[str, Dict[str, Any]]


class Config(BaseModel):
    """Main configuration model."""
    providers: Dict[str, ProviderConfig]
    agent: AgentConfig
    auth: AuthConfig
    memory: MemoryConfig
    tools: ToolConfig
    cli: CLIConfig


def load_config(config_path: Optional[str] = None) -> Config:
    """Load configuration from YAML file."""
    if config_path is None:
        # Prefer test config if it exists
        workspace = Path.home() / ".openclaw" / "workspace"
        default_path = workspace / "llm-harness" / "config.yaml"
        test_path = workspace / "llm-harness" / "config.yaml.test"
        config_path = test_path if test_path.exists() else default_path
        config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, 'r') as f:
        data = yaml.safe_load(f)

    return Config(**data)


def get_config_value(key: str, default: Any = None) -> Any:
    """Get configuration value by dot notation key."""
    try:
        config = load_config()
        keys = key.split('.')
        value = config
        for k in keys:
            value = getattr(value, k)
        return value
    except (AttributeError, ValidationError):
        return default


def get_model_config(model_id: str) -> Optional[ModelConfig]:
    """Get model configuration by ID."""
    try:
        config = load_config()
        for provider_name, provider in config.providers.items():
            for model in provider.models:
                if model.id == model_id:
                    return model
        return None
    except ValidationError:
        return None


def get_provider_config(provider_name: str) -> Optional[ProviderConfig]:
    """Get provider configuration by name."""
    try:
        config = load_config()
        return config.providers.get(provider_name)
    except ValidationError:
        return None


def save_config(config: Config, config_path: Optional[str] = None) -> None:
    """Save configuration to YAML file.
    
    Args:
        config: Config object to save
        config_path: Path to config file (defaults to workspace/config.yaml)
    """
    if config_path is None:
        # Prefer test config if it exists
        workspace = Path.home() / ".openclaw" / "workspace"
        default_path = workspace / "llm-harness" / "config.yaml"
        test_path = workspace / "llm-harness" / "config.yaml.test"
        config_path = test_path if test_path.exists() else default_path
        config_path = Path(config_path)
    
    # Ensure parent directory exists
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert to dict and write
    with open(config_path, 'w') as f:
        yaml.dump(config.model_dump(), f, default_flow_style=False, sort_keys=False)


def get_default_config_path() -> Path:
    """Get the default config file path (prefers config.yaml.test if it exists)."""
    workspace = Path.home() / ".openclaw" / "workspace"
    default_path = workspace / "llm-harness" / "config.yaml"
    test_path = workspace / "llm-harness" / "config.yaml.test"
    return test_path if test_path.exists() else default_path