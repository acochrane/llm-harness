"""Simple test to verify the main CLI workflow."""
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.config import load_config
from core.provider_manager import ProviderManager
from core.llm_engine import LLMEngine


async def test_workflow():
    """Test sending a simple LLM request."""
    print("=" * 60)
    print("Testing LLM Request Workflow")
    print("=" * 60)

    try:
        # Load config
        config = load_config()
        print(f"\n✓ Config loaded successfully")
        print(f"  - Default model: {config.agent.defaultModel}")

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
            config.agent.defaultModel,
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


if __name__ == "__main__":
    # Run async test
    result = asyncio.run(test_workflow())
    
    # Summary
    print("\n" + "=" * 60)
    if result:
        print("✓ Test passed!")
        print("=" * 60)
        sys.exit(0)
    else:
        print("✗ Test failed")
        print("=" * 60)
        sys.exit(1)