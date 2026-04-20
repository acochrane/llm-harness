#!/usr/bin/env python3
"""Test script for history functionality."""
from pathlib import Path
import readline
from cli.history import HistoryManager

# Test 1: Basic history management
def test_basic_history():
    print("Test 1: Basic history management")
    history_file = Path("/tmp/test_llm_harness_history_basic")
    history = HistoryManager(history_file)
    history.clear()
    history.add("test command 1")
    history.add("test command 2")
    history.add("test command 3")

    print(f"History items: {len(history.get_history())}")
    assert len(history.get_history()) == 3, f"Expected 3 history items, got {len(history.get_history())}"

    # Note: readline allows duplicates in memory (this is readline's behavior)
    # If we want to prevent duplicates, we'd need to check the entire history list
    history.add("test command 1")
    assert len(history.get_history()) == 4, "Should add duplicate to history"

    # Test empty commands are not added
    history.add("")
    history.add("   ")
    assert len(history.get_history()) == 4, "Empty commands should not be added"

    print("✓ Test 1 passed")

def test_load_save():
    print("\nTest 2: Load and save history")
    history_file = Path("/tmp/test_llm_harness_history")
    history = HistoryManager(history_file)
    history.clear()
    history.add("first command")
    history.add("second command")
    history.save()

    # Create new manager and load
    history2 = HistoryManager(history_file)
    history2.load()

    history_items = history2.get_history()
    print(f"Loaded history items: {len(history_items)}")
    assert len(history_items) == 2, f"Expected 2 loaded history items, got {len(history_items)}"
    assert history_items[0] == "first command"
    assert history_items[1] == "second command"

    print("✓ Test 2 passed")

def test_limit():
    print("\nTest 3: History limiting")
    history_file = Path("/tmp/test_llm_harness_history_limit_test")
    history = HistoryManager(history_file)
    history.clear()

    # Add many commands
    for i in range(20):
        history.add(f"command {i}")

    history.limit(max_size=5)

    # Load and verify limit
    history2 = HistoryManager(history_file)
    history2.load()

    history_items = history2.get_history()
    print(f"History after limit: {len(history_items)} items")
    assert len(history_items) == 5, f"Expected 5 items after limit, got {len(history_items)}"

    print("✓ Test 3 passed")

def test_readline_integration():
    print("\nTest 4: Readline integration")
    history_file = Path("/tmp/test_llm_harness_history_readline")
    history = HistoryManager(history_file)
    history.clear()

    # Add commands to readline directly
    readline.add_history("readline command 1")
    readline.add_history("readline command 2")
    readline.add_history("readline command 3")
    readline.add_history("readline command 4")

    history_items = history.get_history()
    print(f"Readline history items: {len(history_items)}")
    assert len(history_items) == 4, f"Expected 4 readline history items, got {len(history_items)}"

    print("✓ Test 4 passed")

if __name__ == "__main__":
    try:
        test_basic_history()
        test_load_save()
        test_limit()
        test_readline_integration()
        print("\n✅ All tests passed!")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        exit(1)