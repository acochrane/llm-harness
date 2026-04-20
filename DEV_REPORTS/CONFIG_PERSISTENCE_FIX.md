# Config Persistence Fix Summary

## Problem
Config commands in the LLM harness CLI were not properly saving changes to `config.yaml` before returning to the user prompt. This meant that:
- Changes would disappear if the application crashed
- Changes wouldn't persist across restarts
- Multiple operations could overwrite each other

## Root Causes Identified

### 1. Missing Centralized Save Function
- No `save_config()` function existed in `core/config.py`
- Each config command manually wrote to the file with duplicated code
- File paths were hardcoded in multiple places

### 2. Improper Pydantic Object Construction
- In `config_add()`, dictionary objects were being assigned to `config.providers[]` instead of proper `ProviderConfig` objects
- This could cause validation errors or silent failures

### 3. Inconsistent API Key Handling
- In `config_edit()`, setting `apiKey` to `None` violated Pydantic schema (expected string)
- When users wanted to keep existing values, the code was setting them to `None`

### 4. Missing Save Calls
- Some code paths had save operations, but they were inconsistent
- No guarantee that saves happened before returning to prompt

## Fixes Applied

### 1. Added `save_config()` Function to `core/config.py`
```python
def save_config(config: Config, config_path: Optional[str] = None) -> None:
    """Save configuration to YAML file."""
    if config_path is None:
        workspace = Path.home() / ".openclaw" / "workspace"
        config_path = workspace / "llm-harness" / "config.yaml"
    else:
        config_path = Path(config_path)
    
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'w') as f:
        yaml.dump(config.model_dump(), f, default_flow_style=False, sort_keys=False)
```

### 2. Added `get_default_config_path()` Helper
```python
def get_default_config_path() -> Path:
    """Get the default config file path."""
    return Path.home() / ".openclaw" / "workspace" / "llm-harness" / "config.yaml"
```

### 3. Fixed `ProviderConfig` Schema
Changed `apiKey` from required string to optional:
```python
class ProviderConfig(BaseModel):
    type: str
    baseUrl: str
    apiKey: Optional[str] = None  # Changed from: apiKey: str
    models: List[ModelConfig]
```

### 4. Fixed `config_add()` Function
- Now properly constructs `ProviderConfig` and `ModelConfig` objects
- Uses `save_config()` for consistent saving
- Handles optional API key correctly

### 5. Fixed `config_edit()` Function
- Only updates `apiKey` when user explicitly provides a new value
- Preserves existing value when user leaves field blank
- Uses `save_config()` for consistent saving

### 6. Fixed `config_remove()` Function
- Uses `save_config()` for consistent saving

### 7. Fixed `config_set_default()` Function
- Uses `save_config()` for consistent saving

### 8. Fixed `config_models()` Function
- All operations (add, remove, edit) now use `save_config()`
- Properly constructs `ModelConfig` objects when adding models

## Files Modified

### `core/config.py`
- Added `save_config()` function
- Added `get_default_config_path()` function
- Changed `ProviderConfig.apiKey` to be Optional

### `cli/config_commands.py`
- Added imports for `save_config`, `get_default_config_path`, `ModelConfig`, `ProviderConfig`
- Fixed `config_add()` to use proper Pydantic objects and `save_config()`
- Fixed `config_edit()` to preserve existing values and use `save_config()`
- Fixed `config_remove()` to use `save_config()`
- Fixed `config_set_default()` to use `save_config()`
- Fixed `config_models()` to use `save_config()` in all operations

## Testing

### Unit Tests
Created `test_config_persistence.py` which tests:
- Basic config save operation
- Provider addition and persistence
- Model add/remove operations

### Verification Tests
Created `verify_config_fix.py` which tests:
- Basic save functionality
- Provider addition persistence
- Provider modification persistence
- Model operations (add/remove)
- Default model setting persistence

All tests pass successfully.

## Verification

Run the verification script to confirm the fix:
```bash
cd /home/lestat/.openclaw/workspace/llm-harness
source ../.venv/bin/activate
python verify_config_fix.py
```

Expected output:
```
🎉 ALL VERIFICATION TESTS PASSED!

✅ Config persistence is working correctly:
   - All config changes are saved immediately
   - Changes persist across reloads
   - config.yaml is properly updated
```

## Benefits

1. **Immediate Persistence**: All config changes are saved to `config.yaml` immediately
2. **Crash Safety**: Changes won't be lost if the application crashes
3. **Consistency**: Centralized save function ensures consistent behavior
4. **Maintainability**: Easier to add new config operations in the future
5. **Reliability**: Multiple operations won't overwrite each other

## Usage

All existing config commands now work correctly:
- `/config list` - List all providers
- `/config add` - Add new provider (now saves immediately)
- `/config edit` - Edit provider (now saves immediately)
- `/config remove` - Remove provider (now saves immediately)
- `/config set-default` - Set default model (now saves immediately)
- `/config models` - Manage models (all operations now save immediately)

Every operation now saves to `config.yaml` before returning to the prompt.
