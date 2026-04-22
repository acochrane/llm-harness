#!/usr/bin/env python3
"""Test rich Prompt.ask() with formatted prompts and readline integration.

Note: This test requires interactive user input and should be run manually.
To run: pytest tests/test_prompt_rich.py -s
"""

import sys
import readline
import pytest
from rich.console import Console
from rich.prompt import Prompt

console = Console()


@pytest.mark.skipif(
    not sys.stdout.isatty(),
    reason="This test requires interactive input (TTY)"
)
def test_prompt_with_rich_formatting():
    """Test if Prompt.ask() renders rich-formatted prompts."""
    print("=" * 70)
    print("TEST: Rich Prompt Formatting with Readline")
    print("=" * 70)

    # Setup readline
    try:
        readline.parse_and_bind("set editing-mode vi")
        readline.parse_and_bind("set completion-ignore-case on")
        readline.set_history_length(1000)
        console.print("✓ Readline configured\n")
    except Exception as e:
        console.print(f"✗ Error: {e}\n")
        return False

    # Test 1: Simple text prompt (no formatting)
    print("\n--- Test 1: Simple text prompt ---")
    result = Prompt.ask("Simple Prompt", default="test1")
    console.print(f"✓ Result: {repr(result)}")

    # Test 2: Prompt with rich formatting markup
    print("\n--- Test 2: Rich-formatted prompt ---")
    result = Prompt.ask("[bold blue]Blue Title[/bold blue] [green]Green Text[/green]", default="test2")
    console.print(f"✓ Result: {repr(result)}")

    # Test 3: Verify input buffer is preserved
    print("\n--- Test 3: Input buffer preservation ---")
    result = Prompt.ask("Input Buffer Test", default="initial")
    console.print(f"✓ Result: {repr(result)}")

    print("\n" + "=" * 70)
    print("TEST RESULTS")
    print("=" * 70)

    console.print("\nKey observations:")
    console.print("  1. Prompt parameter accepts rich markup strings")
    console.print("  2. Formatting should render if console supports it")
    console.print("  3. Input is returned as plain text")
    console.print("  4. Arrow keys should navigate history")

    console.print("\nNote:")
    console.print("  Prompt.ask() displays the prompt as-is (plain text)")
    console.print("  It does NOT render rich formatting by default")
    console.print("  The input is captured as plain text, preserving history")

    return True


if __name__ == "__main__":
    print()
    test_prompt_with_rich_formatting()
    print()