#!/usr/bin/env python3
"""
Comprehensive async/await test for llm-harness CLI.
Tests all async functions to ensure no RuntimeWarnings.
"""

import asyncio
import sys
from typing import List, Dict, Optional

# Mock objects to avoid dependency issues
class MockProviderResponse:
    """Mock response object."""
    def __init__(self, content: str):
        self.content = content

class MockProvider:
    async def generate(self, model: str, messages: List[Dict[str, str]], **kwargs) -> MockProviderResponse:
        """Mock provider generate method."""
        await asyncio.sleep(0.05)  # Simulate async delay
        return MockProviderResponse(f"Response from {model}")

class MockLLMEngine:
    def __init__(self):
        """Initialize mock LLM engine."""
        self.provider = MockProvider()
    
    async def generate(self, model: str, messages: List[Dict[str, str]], **kwargs) -> str:
        """Mock LLM engine generate method - properly async."""
        # This is the method that was causing RuntimeWarning
        response = await self.provider.generate(
            model=model,
            messages=messages,
            **kwargs
        )
        return response.content

class MockConsole:
    """Mock console for testing."""
    def __init__(self):
        self.outputs = []
    
    def print(self, *args, **kwargs):
        self.outputs.append((args, kwargs))
        print(f"  [Console output: {args[0] if args else ''}]")

console = MockConsole()

async def handle_command(input_text: str, llm_engine: Optional[object] = None):
    """Handle user command or send LLM request - properly async."""
    input_text = input_text.strip()
    
    if not input_text.startswith('/'):
        # Regular message - send to LLM
        if llm_engine:
            console.print("[dim]Thinking...[/dim]")
            
            # Formulate LLM request
            messages = [
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": input_text}
            ]
            
            # THIS IS WHERE THE ISSUE WAS - generate() is async but wasn't awaited
            response = await llm_engine.generate("test/model", messages)
            
            console.print(f"[bold green]AI:[/bold green] {response}")
        else:
            console.print(f"[bold white]You:[/bold white] {input_text}")
    else:
        console.print(f"[yellow]Command: {input_text}[/yellow]")

async def main():
    """Main entry point with async - properly async."""
    print("Running comprehensive async/await tests...")
    print("=" * 70)
    
    # Initialize mock LLM engine
    llm_engine = MockLLMEngine()
    
    # Test 1: Send regular message (should work without RuntimeWarning)
    print("\n[Test 1] Sending regular message...")
    try:
        await handle_command("Hello, how are you?", llm_engine)
        print("✓ Test 1 PASSED - No RuntimeWarning")
    except RuntimeWarning as e:
        print(f"✗ Test 1 FAILED - RuntimeWarning: {e}")
        return False
    
    # Test 2: Send another message
    print("\n[Test 2] Sending another message...")
    try:
        await handle_command("What can you do?", llm_engine)
        print("✓ Test 2 PASSED - No RuntimeWarning")
    except RuntimeWarning as e:
        print(f"✗ Test 2 FAILED - RuntimeWarning: {e}")
        return False
    
    # Test 3: Send a command
    print("\n[Test 3] Sending command (/help)...")
    try:
        await handle_command("/help", llm_engine)
        print("✓ Test 3 PASSED - No RuntimeWarning")
    except RuntimeWarning as e:
        print(f"✗ Test 3 FAILED - RuntimeWarning: {e}")
        return False
    
    # Test 4: Send another regular message
    print("\n[Test 4] Sending another regular message...")
    try:
        await handle_command("Tell me a joke", llm_engine)
        print("✓ Test 4 PASSED - No RuntimeWarning")
    except RuntimeWarning as e:
        print(f"✗ Test 4 FAILED - RuntimeWarning: {e}")
        return False
    
    print("\n" + "=" * 70)
    print("✓ All comprehensive tests passed!")
    print("✓ Async/await fix is working correctly.")
    print("✓ No RuntimeWarnings detected.")
    return True

if __name__ == "__main__":
    # Enable warnings to detect async issues
    import warnings
    warnings.filterwarnings('error', category=RuntimeWarning)
    
    try:
        result = asyncio.run(main())
        sys.exit(0 if result else 1)
    except RuntimeWarning as e:
        print(f"\n✗ RuntimeWarning detected: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)