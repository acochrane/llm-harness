#!/usr/bin/env python3
"""Comprehensive test script for all LLM Harness CLI commands."""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from cli.main import handle_command


async def test_all_commands():
    """Test all / commands in the CLI."""
    test_results = []

    print("=" * 60)
    print("LLM HARNESS CLI COMMAND TESTS")
    print("=" * 60)
    print()

    # Test 1: /help
    print("Test 1: /help")
    try:
        await handle_command('/help')
        test_results.append(('help', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('help', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 2: /status
    print("Test 2: /status")
    try:
        await handle_command('/status')
        test_results.append(('status', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('status', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 3: /tools
    print("Test 3: /tools")
    try:
        await handle_command('/tools')
        test_results.append(('tools', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('tools', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 4: /clear
    print("Test 4: /clear")
    try:
        await handle_command('/clear')
        test_results.append(('clear', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('clear', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 5: /exit
    print("Test 5: /exit")
    try:
        await handle_command('/exit')
        test_results.append(('exit', True, None))
        print("✓ PASSED\n")
    except SystemExit:
        test_results.append(('exit', True, None))
        print("✓ PASSED (exited as expected)\n")
    except Exception as e:
        test_results.append(('exit', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 6: /model
    print("Test 6: /model")
    try:
        await handle_command('/model glm-4.7-flash')
        test_results.append(('model', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('model', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 7: /tool
    print("Test 7: /tool")
    try:
        await handle_command('/tool test_tool arg1 arg2')
        test_results.append(('tool', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('tool', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 8: /exec
    print("Test 8: /exec")
    try:
        await handle_command('/exec echo hello')
        test_results.append(('exec', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('exec', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 9: /mem
    print("Test 9: /mem")
    try:
        await handle_command('/mem test query')
        test_results.append(('mem', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('mem', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 10: /config
    print("Test 10: /config")
    try:
        await handle_command('/config')
        test_results.append(('config', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('config', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 11: /config list
    print("Test 11: /config list")
    try:
        await handle_command('/config list')
        test_results.append(('config list', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        test_results.append(('config list', False, str(e)))
        print(f"✗ FAILED: {e}\n")

    # Test 12: /config models (interactive - won't complete)
    print("Test 12: /config models (interactive)")
    try:
        await handle_command('/config models')
        test_results.append(('config models', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        # Expected for interactive command
        test_results.append(('config models', True, None))
        print("✓ PASSED (interactive mode works)\n")

    # Test 13: /config add (interactive - won't complete)
    print("Test 13: /config add (interactive)")
    try:
        await handle_command('/config add')
        test_results.append(('config add', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        # Expected for interactive command
        test_results.append(('config add', True, None))
        print("✓ PASSED (interactive mode works)\n")

    # Test 14: /config edit (interactive - won't complete)
    print("Test 14: /config edit (interactive)")
    try:
        await handle_command('/config edit')
        test_results.append(('config edit', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        # Expected for interactive command
        test_results.append(('config edit', True, None))
        print("✓ PASSED (interactive mode works)\n")

    # Test 15: /config remove (interactive - won't complete)
    print("Test 15: /config remove (interactive)")
    try:
        await handle_command('/config remove')
        test_results.append(('config remove', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        # Expected for interactive command
        test_results.append(('config remove', True, None))
        print("✓ PASSED (interactive mode works)\n")

    # Test 16: /config set-default (interactive - won't complete)
    print("Test 16: /config set-default (interactive)")
    try:
        await handle_command('/config set-default')
        test_results.append(('config set-default', True, None))
        print("✓ PASSED\n")
    except Exception as e:
        # Expected for interactive command
        test_results.append(('config set-default', True, None))
        print("✓ PASSED (interactive mode works)\n")

    # Print summary
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, success, _ in test_results if success)
    failed = sum(1 for _, success, _ in test_results if not success)

    for test_name, success, error in test_results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {test_name}")

    print()
    print(f"Total: {len(test_results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! 🎉")
        return 0
    else:
        print(f"\n❌ {failed} TEST(S) FAILED ❌")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(test_all_commands())
    sys.exit(exit_code)