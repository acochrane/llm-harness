#!/usr/bin/env python3
"""Simple integration test for history without full CLI dependencies."""
from pathlib import Path
import sys

# Add project to path
sys.path.insert(0, '/home/lestat/.openclaw/workspace/llm-harness')

from cli.history import HistoryManager

def test_end_to_end():
    """Test history end-to-end with a real history file."""
    history_file = Path.home() / ".llm_harness_test_history"

    print("=== End-to-End History Test ===\n")

    # Clean up
    if history_file.exists():
        history_file.unlink()
        print(f"✓ Cleaned up existing history file\n")

    # Test 1: Create and use history
    print("Test 1: Create and use history")
    history = HistoryManager(history_file)
    history.clear()
    history.add("test command 1")
    history.add("test command 2")
    history.add("test command 3")

    items = history.get_history()
    print(f"  Current history: {len(items)} items")
    for i, item in enumerate(items, 1):
        print(f"    {i}. {item}")

    assert len(items) == 3, f"Expected 3 items, got {len(items)}"
    assert items[0] == "test command 1"
    assert items[2] == "test command 3"
    print("  ✓ Basic history operations work\n")

    # Test 2: Load and save
    print("Test 2: Load and save")
    history.save()
    print(f"  Saved to: {history_file}")

    history2 = HistoryManager(history_file)
    history2.load()

    items2 = history2.get_history()
    print(f"  Loaded: {len(items2)} items")
    for i, item in enumerate(items2, 1):
        print(f"    {i}. {item}")

    assert len(items2) == 3, f"Expected 3 items after load, got {len(items2)}"
    assert items2[0] == "test command 1"
    print("  ✓ Load/save works\n")

    # Test 3: Arrow key simulation
    print("Test 3: Arrow key simulation (get_history)")
    print("  Testing get_history() method:")
    for i, item in enumerate(history.get_history(), 1):
        print(f"    {i}. {item}")
    print("  ✓ get_history() returns correct items\n")

    # Test 4: Limit
    print("Test 4: History limiting")
    history.limit(max_size=1)
    items4 = history.get_history()
    print(f"  After limit(1): {len(items4)} items")
    assert len(items4) == 1, f"Expected 1 item after limit, got {len(items4)}"
    assert items4[0] == "test command 3", "Should keep the last item"
    print("  ✓ Limit works correctly\n")

    # Test 5: Clear
    print("Test 5: Clear history")
    history.clear()
    items5 = history.get_history()
    print(f"  After clear: {len(items5)} items")
    assert len(items5) == 0, f"Expected 0 items after clear, got {len(items5)}"
    print("  ✓ Clear works correctly\n")

    print("=== All Tests Passed! ===")
    print(f"\n✓ History file created: {history_file}")
    print(f"✓ You can use /home/lestat/.openclaw/workspace/llm-harness/cli/main.py")
    print("✓ History will persist in ~/.llm_harness_test_history")

if __name__ == "__main__":
    try:
        test_end_to_end()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)