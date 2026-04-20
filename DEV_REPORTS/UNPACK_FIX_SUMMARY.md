# Unpacking Error Fix Summary

## Problem
The LLM harness CLI was experiencing the error:
```
ValueError: not enough values to unpack (expected 2, got 1)
```

This occurred when sending messages to the LLM.

## Root Cause
Two locations in the code were attempting to unpack the result of `split('/', 1)` without checking if the string actually contained a `/` character:

1. **`core/llm_engine.py` (line 40)**: 
   ```python
   provider_name, model_name = model.split('/', 1)
   ```

2. **`core/provider_manager.py` (line 108)**:
   ```python
   provider_name, model_name = default_model.split('/', 1)
   ```

When the model string was:
- Empty (`""`)
- Missing the provider prefix (e.g., `"glm-4.7-flash"` instead of `"ollama_local/glm-4.7-flash"`)

The `split('/', 1)` would return a list with only 1 element, causing the unpacking to fail.

In the config file (`config.yaml`), the default model was set to an empty string:
```yaml
agent:
  defaultModel: ''
```

## Solution

### Fix 1: `core/llm_engine.py`
Added validation before unpacking:
```python
# Parse provider and model
if not model or '/' not in model:
    raise ValueError(
        f"Invalid model format: '{model}'. "
        "Model must be in format 'provider/model' (e.g., 'ollama_local/glm-4.7-flash')"
    )
provider_name, model_name = model.split('/', 1)
provider = self.provider_manager.get_provider(provider_name)
```

This now raises a clear, helpful error message when an invalid model format is provided.

### Fix 2: `core/provider_manager.py`
Added validation with graceful handling:
```python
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
```

This now:
- Returns `None` if the model is empty or invalid
- Prints a warning if the model format is wrong (but doesn't crash)
- Only unpacks when the format is valid

## Testing
Created `test_unpack_fix.py` to verify the fix handles all cases:
- ✓ Valid model format (`"ollama_local/glm-4.7-flash"`)
- ✓ Empty string (raises helpful error)
- ✓ Model without provider (`"glm-4.7-flash"`) (raises helpful error)
- ✓ Model with multiple slashes (`"provider/model:tag"`)

All tests pass successfully.

## Recommended Action
To fully resolve the issue, update `config.yaml` to set a valid default model:

```yaml
agent:
  defaultModel: 'ollama_local/glm-4.7-flash'  # Or whichever provider/model you want
```

The code will now handle invalid configurations gracefully instead of crashing with an unpacking error.

## Files Modified
1. `/home/lestat/.openclaw/workspace/llm-harness/core/llm_engine.py`
2. `/home/lestat/.openclaw/workspace/llm-harness/core/provider_manager.py`

## Files Created
1. `/home/lestat/.openclaw/workspace/llm-harness/test_unpack_fix.py` - Test verification script
