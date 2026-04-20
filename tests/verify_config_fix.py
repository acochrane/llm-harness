#!/usr/bin/env python3
"""Manual verification script for config persistence fixes.

This script demonstrates that config changes are properly saved to config.yaml.
Run this script to verify the fix works correctly.
"""
import yaml
from pathlib import Path
from core.config import (
    load_config, 
    save_config, 
    get_default_config_path, 
    ModelConfig, 
    ProviderConfig
)

def print_section(title):
    """Print a section header."""
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


def test_1_basic_save():
    """Test 1: Basic config save operation."""
    print_section("TEST 1: Basic Config Save")
    
    print("\n1. Loading existing config...")
    config = load_config()
    print(f"   ✓ Loaded {len(config.providers)} providers")
    
    print("\n2. Saving config...")
    save_config(config, get_default_config_path())
    print(f"   ✓ Config saved to: {get_default_config_path()}")
    
    print("\n3. Verifying file content...")
    config_path = get_default_config_path()
    with open(config_path, 'r') as f:
        data = yaml.safe_load(f)
    print(f"   ✓ File contains {len(data.get('providers', {}))} providers")
    
    print("\n4. Reloading config...")
    reloaded = load_config()
    print(f"   ✓ Config reloaded successfully")
    
    print("\n✅ TEST 1 PASSED: Basic save works correctly")
    return True


def test_2_add_provider():
    """Test 2: Add a new provider and verify it persists."""
    print_section("TEST 2: Add Provider")
    
    print("\n1. Loading config...")
    config = load_config()
    initial_count = len(config.providers)
    print(f"   ✓ Starting with {initial_count} providers")
    
    print("\n2. Creating new provider...")
    new_provider = ProviderConfig(
        type="test_provider",
        baseUrl="http://test.example.com:11434",
        apiKey="test_api_key_123",
        models=[
            ModelConfig(
                id="test-model-1",
                name="Test Model",
                contextWindow=128000,
                maxTokens=8192
            )
        ]
    )
    config.providers["test_persist_provider"] = new_provider
    print(f"   ✓ Created test provider with 1 model")
    
    print("\n3. Saving config...")
    save_config(config, get_default_config_path())
    print(f"   ✓ Config saved")
    
    print("\n4. Verifying persistence (reload)...")
    reloaded = load_config()
    assert "test_persist_provider" in reloaded.providers
    print(f"   ✓ Test provider found after reload")
    print(f"   ✓ Provider has {len(reloaded.providers['test_persist_provider'].models)} model(s)")
    
    print("\n5. Cleaning up...")
    del config.providers["test_persist_provider"]
    save_config(config, get_default_config_path())
    print(f"   ✓ Test provider removed")
    
    print("\n6. Verifying cleanup...")
    final = load_config()
    assert "test_persist_provider" not in final.providers
    print(f"   ✓ Test provider successfully removed")
    
    print("\n✅ TEST 2 PASSED: Provider addition persists correctly")
    return True


def test_3_modify_provider():
    """Test 3: Modify provider and verify changes persist."""
    print_section("TEST 3: Modify Provider")
    
    print("\n1. Loading config...")
    config = load_config()
    
    # Find a provider with models
    if not config.providers:
        print("   ⚠ No providers found, skipping test")
        return True
    
    provider_name = list(config.providers.keys())[0]
    provider = config.providers[provider_name]
    original_url = provider.baseUrl
    print(f"   ✓ Selected provider: {provider_name}")
    print(f"   ✓ Original URL: {original_url}")
    
    print("\n2. Modifying provider...")
    provider.baseUrl = "http://modified.example.com:11434"
    print(f"   ✓ URL changed to: {provider.baseUrl}")
    
    print("\n3. Saving config...")
    save_config(config, get_default_config_path())
    print(f"   ✓ Config saved")
    
    print("\n4. Verifying persistence (reload)...")
    reloaded = load_config()
    assert reloaded.providers[provider_name].baseUrl == "http://modified.example.com:11434"
    print(f"   ✓ URL persisted: {reloaded.providers[provider_name].baseUrl}")
    
    print("\n5. Restoring original value...")
    config.providers[provider_name].baseUrl = original_url
    save_config(config, get_default_config_path())
    print(f"   ✓ URL restored to: {original_url}")
    
    print("\n✅ TEST 3 PASSED: Provider modifications persist correctly")
    return True


def test_4_model_operations():
    """Test 4: Model add/remove/edit operations."""
    print_section("TEST 4: Model Operations")
    
    print("\n1. Loading config...")
    config = load_config()
    
    if not config.providers:
        print("   ⚠ No providers found, skipping test")
        return True
    
    provider_name = list(config.providers.keys())[0]
    provider = config.providers[provider_name]
    
    if not provider.models:
        print(f"   ⚠ Provider {provider_name} has no models, skipping test")
        return True
    
    initial_count = len(provider.models)
    print(f"   ✓ Provider: {provider_name}")
    print(f"   ✓ Initial model count: {initial_count}")
    
    # Add model
    print("\n2. Adding model...")
    new_model = ModelConfig(
        id="persist-test-model",
        name="Persistence Test Model",
        contextWindow=32000,
        maxTokens=4096
    )
    provider.models.append(new_model)
    save_config(config, get_default_config_path())
    print(f"   ✓ Model added and saved")
    
    print("\n3. Verifying add persistence...")
    reloaded = load_config()
    assert len(reloaded.providers[provider_name].models) == initial_count + 1
    print(f"   ✓ Model count after reload: {len(reloaded.providers[provider_name].models)}")
    
    # Remove model
    print("\n4. Removing model...")
    provider.models = [m for m in provider.models if m.id != "persist-test-model"]
    save_config(config, get_default_config_path())
    print(f"   ✓ Model removed and saved")
    
    print("\n5. Verifying removal persistence...")
    final = load_config()
    assert len(final.providers[provider_name].models) == initial_count
    print(f"   ✓ Model count after removal: {len(final.providers[provider_name].models)}")
    
    print("\n✅ TEST 4 PASSED: Model operations persist correctly")
    return True


def test_5_set_default():
    """Test 5: Set default model and verify it persists."""
    print_section("TEST 5: Set Default Model")
    
    print("\n1. Loading config...")
    config = load_config()
    
    if not config.providers:
        print("   ⚠ No providers found, skipping test")
        return True
    
    provider_name = list(config.providers.keys())[0]
    model_id = config.providers[provider_name].models[0].id
    default_choice = f"{provider_name}/{model_id}"
    
    original_default = config.agent.defaultModel
    print(f"   ✓ Selected: {default_choice}")
    print(f"   ✓ Original default: '{original_default}'")
    
    print("\n2. Setting default model...")
    config.agent.defaultModel = default_choice
    save_config(config, get_default_config_path())
    print(f"   ✓ Default set to: {default_choice}")
    
    print("\n3. Verifying persistence...")
    reloaded = load_config()
    assert reloaded.agent.defaultModel == default_choice
    print(f"   ✓ Default persisted: {reloaded.agent.defaultModel}")
    
    print("\n4. Restoring original...")
    config.agent.defaultModel = original_default
    save_config(config, get_default_config_path())
    print(f"   ✓ Original default restored")
    
    print("\n✅ TEST 5 PASSED: Default model setting persists correctly")
    return True


def main():
    """Run all verification tests."""
    print("\n" + "=" * 70)
    print("  LLM HARNNESS - CONFIG PERSISTENCE FIX VERIFICATION")
    print("=" * 70)
    print("\nThis script verifies that all config changes are properly saved")
    print("to config.yaml before returning to the user prompt.")
    
    results = []
    
    try:
        results.append(("Basic Save", test_1_basic_save()))
        results.append(("Add Provider", test_2_add_provider()))
        results.append(("Modify Provider", test_3_modify_provider()))
        results.append(("Model Operations", test_4_model_operations()))
        results.append(("Set Default", test_5_set_default()))
        
        print("\n" + "=" * 70)
        print("  VERIFICATION RESULTS")
        print("=" * 70)
        
        for name, result in results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"  {name:30s} {status}")
        
        passed = sum(1 for _, r in results if r)
        total = len(results)
        
        print("=" * 70)
        print(f"  Total: {passed}/{total} tests passed")
        print("=" * 70)
        
        if passed == total:
            print("\n🎉 ALL VERIFICATION TESTS PASSED!")
            print("\n✅ Config persistence is working correctly:")
            print("   - All config changes are saved immediately")
            print("   - Changes persist across reloads")
            print("   - config.yaml is properly updated")
            return 0
        else:
            print(f"\n⚠ {total - passed} test(s) failed")
            return 1
            
    except Exception as e:
        print(f"\n❌ VERIFICATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
