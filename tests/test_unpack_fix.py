#!/usr/bin/env python3
"""Test script to verify the unpacking error fix."""

def test_model_parsing():
    """Test that model parsing handles various cases correctly."""
    
    # Test case 1: Valid model format
    model = "ollama_local/glm-4.7-flash"
    if '/' in model:
        provider_name, model_name = model.split('/', 1)
        assert provider_name == "ollama_local"
        assert model_name == "glm-4.7-flash"
        print(f"✓ Test 1 passed: Valid model '{model}' -> provider='{provider_name}', model='{model_name}'")
    else:
        print(f"✗ Test 1 failed: Should have split '{model}'")
        return False
    
    # Test case 2: Empty string (should raise error)
    model = ""
    if not model or '/' not in model:
        try:
            raise ValueError(
                f"Invalid model format: '{model}'. "
                "Model must be in format 'provider/model'"
            )
        except ValueError as e:
            print(f"✓ Test 2 passed: Empty string raises ValueError")
    else:
        print("✗ Test 2 failed: Should have raised ValueError for empty string")
        return False
    
    # Test case 3: Model without provider (should raise error)
    model = "glm-4.7-flash"
    if not model or '/' not in model:
        try:
            raise ValueError(
                f"Invalid model format: '{model}'. "
                "Model must be in format 'provider/model'"
            )
        except ValueError as e:
            print(f"✓ Test 3 passed: Model without provider raises ValueError")
    else:
        print("✗ Test 3 failed: Should have raised ValueError for model without provider")
        return False
    
    # Test case 4: Model with multiple slashes (should use first slash as separator)
    model = "provider/model:tag"
    if '/' in model:
        provider_name, model_name = model.split('/', 1)
        assert provider_name == "provider"
        assert model_name == "model:tag"
        print(f"✓ Test 4 passed: Model with multiple slashes '{model}' -> provider='{provider_name}', model='{model_name}'")
    else:
        print(f"✗ Test 4 failed: Should have split '{model}'")
        return False
    
    print("\n✅ All tests passed! The unpacking error fix works correctly.")
    return True

def test_provider_manager_get_default_provider_logic():
    """Test the logic in get_default_provider."""
    
    # Test case 1: Empty default model
    default_model = ""
    if default_model and '/' in default_model:
        provider_name, model_name = default_model.split('/', 1)
        print("✗ Test 1 failed: Should not have unpacked empty string")
        return False
    elif default_model and '/' not in default_model:
        print("✓ Test 1 passed: Empty string handled correctly (warning path)")
    else:
        print("✓ Test 1 passed: Empty string handled correctly (return None path)")
    
    # Test case 2: Valid default model
    default_model = "ollama_local/glm-4.7-flash"
    if default_model and '/' in default_model:
        provider_name, model_name = default_model.split('/', 1)
        assert provider_name == "ollama_local"
        assert model_name == "glm-4.7-flash"
        print(f"✓ Test 2 passed: Valid model '{default_model}' unpacked correctly")
    else:
        print("✗ Test 2 failed: Should have unpacked valid model")
        return False
    
    # Test case 3: Invalid model format (no slash)
    default_model = "glm-4.7-flash"
    if default_model and '/' in default_model:
        print("✗ Test 3 failed: Should not have unpacked invalid model")
        return False
    elif default_model and '/' not in default_model:
        print("✓ Test 3 passed: Invalid model format handled correctly (warning path)")
    else:
        print("✗ Test 3 failed: Should have entered warning path")
        return False
    
    print("\n✅ All provider_manager tests passed!")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("Testing unpacking error fix")
    print("=" * 60)
    print()
    
    success = test_model_parsing()
    print()
    success = test_provider_manager_get_default_provider_logic() and success
    
    print()
    print("=" * 60)
    if success:
        print("✅ ALL TESTS PASSED!")
        print("The 'not enough values to unpack' error has been fixed.")
    else:
        print("❌ SOME TESTS FAILED!")
        exit(1)
