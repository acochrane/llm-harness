"""Test script to verify the LLM request workflow works."""
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.config import load_config
from core.provider_manager import ProviderManager
from core.llm_engine import LLMEngine


async def test_llm_request():
    """Test sending a simple LLM request."""
    print("=" * 60)
    print("Testing LLM Request Workflow")
    print("=" * 60)

    try:
        # Load config
        config = load_config()
        print(f"\n✓ Config loaded successfully")
        print(f"  - Default model: {config.agent.get('defaultModel', 'Not set')}")

        # Initialize LLM engine
        provider_manager = ProviderManager(config)
        llm_engine = LLMEngine(provider_manager)
        print(f"✓ LLM engine initialized")

        # Test with a simple message
        print("\n" + "-" * 60)
        print("Sending test request...")
        print("-" * 60)

        messages = [
            {"role": "system", "content": "You are a helpful AI assistant."},
            {"role": "user", "content": "Say 'Hello, I am working correctly!'"}
        ]

        response = await llm_engine.generate(
            config.agent.get('defaultModel', 'ollama_local/glm-4.7-flash'),
            messages
        )

        print(f"\n✓ Response received:")
        print(f"\n{response}\n")

        return True

    except FileNotFoundError:
        print("\n✗ Error: config.yaml not found")
        print("  Please ensure config.yaml is in the working directory")
        return False
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_workflow():
    """Test the workflow in main loop."""
    print("\n" + "=" * 60)
    print("Simulating User Input Workflow")
    print("=" * 60)

    try:
        # Load config
        config = load_config()

        # Initialize LLM engine
        provider_manager = ProviderManager(config)
        llm_engine = LLMEngine(provider_manager)

        print("\n✓ Workflow components ready")
        print(f"  - Default model: {config.agent.get('defaultModel', 'Not set')}")
        print(f"  - Providers: {list(config.providers.keys())}")
        print(f"  - Tools enabled: {len(config.tools.enabled)}")

        # Simulate user input
        user_input = "What is the meaning of life?"
        print(f"\n✓ User input: '{user_input}'")

        # Formulate LLM request
        messages = [
            {"role": "system", "content": "You are a helpful AI assistant."},
            {"role": "user", "content": user_input}
        ]
        print("✓ LLM request formulated")

        # Send to LLM
        default_model = config.agent.get('defaultModel', 'ollama_local/glm-4.7-flash')
        print(f"✓ Sending to model: {default_model}")

        response = llm_engine.generate(default_model, messages)
        print(f"\n✓ Response received: {response[:100]}...")

        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # Run async test
    result = asyncio.run(test_llm_request())
    
    # Run workflow test
    workflow_ok = test_workflow()
    
    # Summary
    print("\n" + "=" * 60)
    if result and workflow_ok:
        print("✓ All tests passed!")
        print("=" * 60)
        sys.exit(0)
    else:
        print("✗ Some tests failed")
        print("=" * 60)
        sys.exit(1)