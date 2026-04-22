#!/usr/bin/env python3
"""Test model removal functionality."""

import yaml
from pathlib import Path

# Load the config
config_path = Path.home() / ".openclaw" / "workspace" / "llm-harness" / "config.yaml.test"

with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

print("Before removal:")
for provider_name, provider in config['providers'].items():
    print(f"\n{provider_name}:")
    for model in provider['models']:
        print(f"  - {model['id']}")

# Remove a model (e.g., from ollama_spark)
model_to_remove = "glm-4.7-flash:latest"
print(f"\n\nRemoving model: {model_to_remove}")

for provider_name, provider in config['providers'].items():
    if provider_name == 'ollama_spark':
        original_count = len(provider['models'])
        print(f"  Original count: {original_count}")

        for i, model in enumerate(provider['models']):
            if model['id'] == model_to_remove:
                del provider['models'][i]
                print(f"  ✓ Model removed from {provider_name}")

                # Save the config
                with open(config_path, 'w') as f:
                    yaml.dump(config, f, default_flow_style=False, sort_keys=False)
                print(f"  ✓ Config saved")

                print(f"  New count: {len(provider['models'])}")
                break

# Reload and verify
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

print("\n\nAfter removal:")
for provider_name, provider in config['providers'].items():
    print(f"\n{provider_name}:")
    for model in provider['models']:
        print(f"  - {model['id']}")

# Check if the model was actually removed
model_found = False
for provider_name, provider in config['providers'].items():
    if provider_name == 'ollama_spark':
        for model in provider['models']:
            if model['id'] == model_to_remove:
                model_found = True
                break

if not model_found:
    print(f"\n✓ SUCCESS: Model '{model_to_remove}' was successfully removed and saved!")
else:
    print(f"\n✗ FAILED: Model '{model_to_remove}' still exists!")
