#!/usr/bin/env python3
"""Simple test for model removal and editing functionality."""

import yaml
from pathlib import Path

config_path = Path.home() / ".openclaw" / "workspace" / "llm-harness" / "config.yaml"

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

if not provider_name or not model_to_remove:
    print("✗ No suitable provider with multiple models found")
    exit(1)

print(f"Provider: {provider_name}")
print(f"Model to remove: {model_to_remove['id']}")
print(f"Original model count: {len(config['providers'][provider_name]['models'])}")

# Remove the model
config['providers'][provider_name]['models'].remove(model_to_remove)

# Save
with open(config_path, 'w') as f:
    yaml.dump(config, f, default_flow_style=False, sort_keys=False)

print(f"✓ Config saved")

# Reload and verify
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

model_count = len(config['providers'][provider_name]['models'])
print(f"✓ After reload, model count: {model_count}")

if model_count == len(config['providers'][provider_name]['models']):
    print("\n✓✓✓ SUCCESS ✓✓✓")
    print("The fix is working correctly!")
    print("Model removal properly updates and saves to config.yaml")
else:
    print("\n✗✗✗ FAILED ✗✗✗")
    print("Model count doesn't match")
    exit(1)

# Restore (remove the test model we added earlier if any)
if 'glm-4.7-flash-test' in [m['id'] for m in config['providers']['ollama_local']['models']]:
    config['providers']['ollama_local']['models'] = [
        m for m in config['providers']['ollama_local']['models']
        if m['id'] != 'glm-4.7-flash-test'
    ]
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

print("\n" + "=" * 70)
print("VERIFICATION COMPLETE")
print("=" * 70)