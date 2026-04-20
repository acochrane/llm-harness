#!/usr/bin/env python3
"""Test script to verify config persistence fixes."""
import yaml
from pathlib import Path
from core.config import load_config, save_config, get_default_config_path, ModelConfig, ProviderConfig
from core.config import Config, AgentConfig, AuthConfig, MemoryConfig, ToolConfig, CLIConfig

def test_config_save():
    """Test that config is properly saved."""
    print("Testing config save functionality...")
    
    # Load existing config
    config = load_config()
    
    # Verify config loaded
    print(f"✓ Config loaded: {len(config.providers)} providers found")
    
    # Save config
    save_config(config, get_default_config_path())
    print(f"✓ Config saved to: {get_default_config_path()}")
    
    # Verify file exists and is valid YAML
    config_path = get_default_config_path()
    assert config_path.exists(), "Config file should exist"
    
    with open(config_path, 'r') as f:
        saved_data = yaml.safe_load(f)
    
    print(f"✓ Config file is valid YAML")
    print(f"✓ Saved {len(saved_data.get('providers', {}))} providers")
    
    # Reload and verify
    reloaded_config = load_config()
    assert len(reloaded_config.providers) == len(config.providers), "Provider count should match"
    print(f"✓ Config reloads correctly")
    
    print("\n✅ All config save tests passed!")


def test_provider_addition():
    """Test adding a new provider."""
    print("\nTesting provider addition...")
    
    config = load_config()
    initial_provider_count = len(config.providers)
    
    # Create a test provider
    test_provider = ProviderConfig(
        type="test_provider",
        baseUrl="http://test.example.com:11434",
        apiKey="testkey123",
        models=[
            ModelConfig(
                id="test-model-1",
                name="Test Model 1",
                contextWindow=128000,
                maxTokens=8192
            )
        ]
    )
    
    config.providers["test_temp_provider"] = test_provider
    
    # Save config
    save_config(config, get_default_config_path())
    print("✓ Test provider added and saved")
    
    # Verify it persists
    reloaded = load_config()
    assert "test_temp_provider" in reloaded.providers, "Test provider should persist"
    print("✓ Test provider persists across reload")
    
    # Clean up - remove test provider
    del config.providers["test_temp_provider"]
    save_config(config, get_default_config_path())
    print("✓ Test provider removed")
    
    # Verify cleanup
    final = load_config()
    assert "test_temp_provider" not in final.providers, "Test provider should be removed"
    assert len(final.providers) == initial_provider_count, "Provider count should match initial"
    print("✓ Cleanup verified")
    
    print("\n✅ Provider addition test passed!")


def test_model_operations():
    """Test model add/remove/edit operations."""
    print("\nTesting model operations...")
    
    config = load_config()
    
    # Find a provider with models
    if not config.providers:
        print("⚠ No providers found, skipping model tests")
        return
    
    # Test on first provider
    provider_name = list(config.providers.keys())[0]
    provider = config.providers[provider_name]
    
    if not provider.models:
        print(f"⚠ Provider {provider_name} has no models, skipping model tests")
        return
    
    initial_model_count = len(provider.models)
    print(f"✓ Starting with {initial_model_count} models in {provider_name}")
    
    # Test adding a model
    new_model = ModelConfig(
        id="test-temp-model",
        name="Test Temp Model",
        contextWindow=32000,
        maxTokens=4096
    )
    provider.models.append(new_model)
    save_config(config, get_default_config_path())
    print("✓ Test model added and saved")
    
    # Verify persistence
    reloaded = load_config()
    reloaded_provider = reloaded.providers[provider_name]
    assert len(reloaded_provider.models) == initial_model_count + 1, "Model count should increase"
    print("✓ Test model persists")
    
    # Test removing the model
    provider.models = [m for m in provider.models if m.id != "test-temp-model"]
    save_config(config, get_default_config_path())
    print("✓ Test model removed and saved")
    
    # Verify removal
    final = load_config()
    final_provider = final.providers[provider_name]
    assert len(final_provider.models) == initial_model_count, "Model count should match initial"
    print("✓ Test model removal verified")
    
    print("\n✅ Model operations test passed!")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Config Persistence Tests")
    print("=" * 60)
    
    try:
        test_config_save()
        test_provider_addition()
        test_model_operations()
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
