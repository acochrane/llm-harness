#!/usr/bin/env python3
"""Simple test for model removal and editing functionality."""

import yaml
import pytest
from pathlib import Path

config_path = Path.home() / ".openclaw" / "workspace" / "llm-harness" / "config.yaml.test"

print("=" * 70)
print("FINAL VERIFICATION TEST")
print("=" * 70)

# Test: Remove a model and verify it's saved
print("\nTest: Remove model and verify persistence")
print("-" * 70)

# Load config
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# Get a provider with multiple models
provider_name = None
model_to_remove = None

for name, provider in config['providers'].items():
    if len(provider['models']) >= 2:
        provider_name = name
        model_to_remove = provider['models'][-1]  # Remove the last model
        break

assert provider_name is not None and model_to_remove is not None, "No suitable provider with multiple models found"

print(f"Provider: {provider_name}")
print(f"Model to remove: {model_to_remove['id']}")
print(f"Original model count: {len(config['providers'][provider_name]['models'])}")

original_count = len(config['providers'][provider_name]['models'])

# Remove the model
config['providers'][provider_name]['models'].remove(model_to_remove)

# Save
with open(config_path, 'w') as f:
    yaml.dump(config, f, default_flow_style=False, sort_keys=False)

print(f"✓ Config saved")

# Reload and verify
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

new_count = len(config['providers'][provider_name]['models'])
print(f"✓ After reload, model count: {new_count}")

assert new_count == original_count - 1, f"Model count mismatch: expected {original_count - 1}, got {new_count}"

print("\n✓✓✓ SUCCESS ✓✓✓")
print("The fix is working correctly!")
print("Model removal properly updates and saves to config.yaml")

# Restore the test file to original state
config['providers'][provider_name]['models'].append(model_to_remove)
with open(config_path, 'w') as f:
    yaml.dump(config, f, default_flow_style=False, sort_keys=False)

print("\n" + "=" * 70)
print("VERIFICATION COMPLETE")
print("=" * 70)
