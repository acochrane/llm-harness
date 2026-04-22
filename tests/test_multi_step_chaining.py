"""Tests for multi-step task chaining functionality.

This test suite validates the multi-step chaining mechanism that allows the LLM
to perform sequential tool calls when a single tool execution is insufficient
to answer the user's original query.

## Multi-Step Chaining Flow Overview

The chaining mechanism works as follows:

1. User submits a query (e.g., "What's the weather in Albuquerque?")
2. LLM responds with a tool call (e.g., web_search(query="weather Albuquerque"))
3. Tool executes and returns output
4. ToolCallParser.analyze_tool_output() examines the output:
   - If sufficient: return result to user
   - If insufficient: generate a synthetic message asking LLM for next action
5. Synthetic message is appended to conversation history
6. LLM receives the synthetic message and decides next action (e.g., web_fetch)
7. Process repeats until sufficient information is gathered

## Key Components Tested

- analyze_tool_output(): Determines if tool output is sufficient
- create_synthetic_message(): Generates follow-up prompts for LLM
- ToolCallParser: Core logic for parsing and analyzing tool outputs

## Example Chaining Scenarios

### Scenario 1: Web Search -> Fetch -> Answer
1. User: "What's the weather in Albuquerque?"
2. LLM: web_search(query="weather Albuquerque")
3. Search returns: "Current weather... URL: https://weather.example.com"
4. Parser detects URL in results -> insufficient, suggests web_fetch
5. LLM: web_fetch(url="https://weather.example.com")
6. Fetch returns full weather details
7. Parser determines sufficient -> return to user

### Scenario 2: Web Search -> No Results -> Reformulate
1. User: "What's the weather on planet Mars?"
2. LLM: web_search(query="weather planet Mars")
3. Search returns: "No results found"
4. Parser detects no results -> insufficient, suggests reformulating
5. LLM: Either reformulates or explains cannot answer
"""
import pytest
from core.parser import ToolCallParser


class TestMultiStepChaining:
    """Test cases for analyze_tool_output and create_synthetic_message.
    
    These tests validate the core logic that drives multi-step chaining.
    Each test represents a specific scenario in the chaining workflow.
    """

    @pytest.fixture
    def parser(self):
        """Create a parser instance for testing."""
        from rich.console import Console
        return ToolCallParser(Console())

    def test_web_search_with_urls_needs_fetch(self, parser):
        """Web search results with URLs should trigger follow-up fetch.
        
        Scenario: User asks a question, LLM does web_search, results contain URLs.
        
        Expected behavior:
        - Search results with URLs are considered INSUFFICIENT because snippets
          typically don't contain complete information
        - Parser should suggest using web_fetch on the most relevant URL
        - A synthetic follow-up message should be generated to prompt LLM
        
        This is the most common chaining scenario: search -> find URL -> fetch -> answer
        """
        output = """Search results:
1. Example
   URL: https://example.com
   Some description here
"""
        result = parser.analyze_tool_output("web_search", output, "test query")
        
        # Key assertions for chaining:
        assert result['sufficient'] is False  # Not enough info yet
        assert result['suggested_action'] is not None  # Has a suggestion
        assert 'web_fetch' in result['suggested_action']  # Suggests fetching
        assert result['followup_message'] is not None  # Has message for LLM

    def test_web_search_no_results(self, parser):
        """Web search returning 'No results found' should trigger reformulation.
        
        Scenario: LLM's search query returns no results.
        
        Expected behavior:
        - Output is INSUFFICIENT (can't answer without information)
        - Parser suggests reformulating the search query
        - Follow-up message guides LLM to try different keywords or approach
        
        This prevents the system from giving up when initial search fails.
        """
        output = "No results found for 'test'"
        result = parser.analyze_tool_output("web_search", output, "test query")
        
        assert result['sufficient'] is False  # Can't answer yet
        assert 'reformulating' in result['suggested_action'].lower()  # Try again
        assert result['followup_message'] is not None  # Guide LLM

    def test_web_search_error(self, parser):
        """Web search returning an error should trigger alternative approach.
        
        Scenario: web_search tool encounters an error (API timeout, network issue, etc.)
        
        Expected behavior:
        - Output is INSUFFICIENT (error doesn't answer the query)
        - Follow-up message guides LLM to try alternative approaches
        - LLM might retry, use different tool, or explain the issue
        
        This handles transient failures gracefully instead of crashing.
        """
        output = "Error: API timeout"
        result = parser.analyze_tool_output("web_search", output, "test query")
        
        assert result['sufficient'] is False  # Error != answer
        assert result['followup_message'] is not None  # Guide LLM

    def test_web_fetch_success(self, parser):
        """Successful web_fetch should be considered SUFFICIENT.
        
        Scenario: LLM fetched content from a URL after search returned a link.
        
        Expected behavior:
        - Fetched content is typically SUFFICIENT to answer the query
        - No follow-up action needed
        - Parser returns None for synthetic message
        
        This is the common "final step" in a search->fetch->answer chain.
        Once we have the actual content, we can provide a comprehensive answer.
        """
        output = """Content from https://example.com:

# Article Title

This is the content of the article.
"""
        result = parser.analyze_tool_output("web_fetch", output, "test query")
        
        # Successful fetch = we have the content, can answer
        assert result['sufficient'] is True
        assert result['suggested_action'] is None  # No action needed
        assert result['followup_message'] is None  # No follow-up needed

    def test_web_fetch_error(self, parser):
        """Web fetch returning an error should trigger alternative approach.
        
        Scenario: LLM tried to fetch a URL but the fetch failed.
        
        Expected behavior:
        - Output is INSUFFICIENT (error doesn't answer the query)
        - Parser suggests trying a different URL or approach
        - LLM might try another URL from search results or use different method
        
        This handles fetch failures gracefully within the chaining flow.
        """
        output = "Error performing fetch: Connection timeout"
        result = parser.analyze_tool_output("web_fetch", output, "test query")
        
        assert result['sufficient'] is False  # Error != answer
        assert result['followup_message'] is not None  # Guide LLM

    def test_web_fetch_no_content(self, parser):
        """Web fetch returning empty/no content should trigger alternative.
        
        Scenario: Fetch succeeded but the URL had no extractable content.
        
        Expected behavior:
        - Output is INSUFFICIENT (no content to answer query)
        - Parser suggests trying a different URL
        - LLM might try another source or reformulate approach
        
        This distinguishes between fetch errors and empty results.
        """
        output = "No content could be extracted from the URL"
        result = parser.analyze_tool_output("web_fetch", output, "test query")
        
        assert result['sufficient'] is False  # No content = can't answer
        assert result['followup_message'] is not None  # Guide LLM

    def test_web_fetch_with_error_word_in_content(self, parser):
        """Web fetch content containing the word 'Error' should still be sufficient.
        
        Scenario: Fetched content legitimately discusses error handling or similar topics.
        
        Expected behavior:
        - Content is SUFFICIENT even if it contains the word "Error"
        - Parser must distinguish between "Error: ..." as a message vs "Error" in content
        - No false positives that would break the chaining flow
        
        This is a critical edge case: we don't want valid content to be rejected
        just because it mentions the word "error" in its text.
        """
        output = """Content from https://example.com:

# Error Handling Guide

This article explains how to handle errors properly.
"""
        result = parser.analyze_tool_output("web_fetch", output, "test query")
        
        # KEY: "Error" in content != fetch error
        # Our parser checks for specific error patterns like "Error performing fetch"
        assert result['sufficient'] is True  # Valid content
        assert result['followup_message'] is None  # No follow-up needed

    def test_bash_exec_success(self, parser):
        """Successful bash_exec output should be considered SUFFICIENT.
        
        Scenario: LLM executed a shell command and got valid output.
        
        Expected behavior:
        - Command output is SUFFICIENT (even if just listing files)
        - No follow-up action needed
        - LLM can interpret the results and provide an answer
        
        Bash commands typically return direct results that don't require chaining.
        The LLM interprets the output and formulates the final answer.
        """
        output = """total 1234
drwxr-xr-x  5 user user  4096 Jan 1 12:00 .
drwxr-xr-x 10 user user  4096 Jan 1 12:00 ..
-rw-r--r--  1 user user    42 Jan 1 12:00 file.txt
"""
        result = parser.analyze_tool_output("bash_exec", output, "test query")
        
        # Valid command output = sufficient
        assert result['sufficient'] is True
        assert result['followup_message'] is None  # No follow-up needed

    def test_bash_exec_command_not_found(self, parser):
        """Bash exec with 'command not found' error should trigger correction.
        
        Scenario: LLM executed a command that doesn't exist on the system.
        
        Expected behavior:
        - Output is INSUFFICIENT (error doesn't answer the query)
        - Parser suggests correcting the command
        - LLM might try a different command or explain the issue
        
        This handles the case where LLM suggests an invalid command.
        """
        output = "bash: nonexistent_command: command not found"
        result = parser.analyze_tool_output("bash_exec", output, "test query")
        
        assert result['sufficient'] is False  # Error != answer
        assert 'correcting' in result['suggested_action'].lower()  # Fix command
        assert result['followup_message'] is not None  # Guide LLM

    def test_bash_exec_permission_denied(self, parser):
        """Bash exec with 'permission denied' error should trigger alternative.
        
        Scenario: LLM tried to execute a command without proper permissions.
        
        Expected behavior:
        - Output is INSUFFICIENT (error doesn't answer the query)
        - Parser suggests alternative approach
        - LLM might try a different command or explain the limitation
        
        This handles permission errors within the chaining flow.
        """
        output = "ls: cannot access '/root/secret': Permission denied"
        result = parser.analyze_tool_output("bash_exec", output, "test query")
        
        assert result['sufficient'] is False  # Error != answer
        assert result['followup_message'] is not None  # Guide LLM

    def test_bash_exec_with_error_word_in_output(self, parser):
        """Bash output containing 'Error' word should still be sufficient if not an actual error.
        
        Scenario: LLM ran a command that searched for or displayed log messages containing "Error".
        
        Expected behavior:
        - Output is SUFFICIENT if the command executed successfully
        - The word "Error" in the OUTPUT content != execution error
        - Parser must distinguish between "Error executing command" vs "ERROR: connection timeout" in logs
        
        This is a critical edge case similar to test_web_fetch_with_error_word_in_content.
        We don't want valid command output to be rejected just because it mentions "error" in logs.
        """
        output = """Log file contents:
2024-01-01 INFO Starting application
2024-01-01 ERROR Connection timeout
2024-01-01 INFO Retrying...
2024-01-01 INFO Success!
"""
        result = parser.analyze_tool_output("bash_exec", output, "test query")
        
        # KEY: "ERROR" in log content != bash execution error
        # Our parser checks for specific error patterns like "Error executing" or "command not found"
        assert result['sufficient'] is True  # Command ran successfully
        # Note: Current implementation checks for specific error patterns, so this passes

    def test_create_synthetic_message_when_sufficient(self, parser):
        """Should return None when output is sufficient (no chaining needed).
        
        Scenario: Tool executed successfully and output answers the query.
        
        Expected behavior:
        - create_synthetic_message() returns None
        - No follow-up message is generated
        - Chaining stops, result is returned to user
        
        This tests the "happy path" where no further action is needed.
        """
        output = "Content from URL:\n\nSome useful information."
        result = parser.create_synthetic_message("web_fetch", output, "test query")
        
        assert result is None  # No synthetic message needed

    def test_create_synthetic_message_when_insufficient(self, parser):
        """Should return synthetic message when output is insufficient (chaining needed).
        
        Scenario: Tool returned an error or incomplete results.
        
        Expected behavior:
        - create_synthetic_message() returns a message dict
        - Message has role='user' (to be sent back to LLM)
        - Content includes the tool output and guidance for next action
        
        This is the core of multi-step chaining: when output is insufficient,
        we generate a message to prompt the LLM for the next action.
        """
        output = "No results found for 'test'"
        result = parser.create_synthetic_message("web_search", output, "test query")
        
        assert result is not None  # Synthetic message generated
        assert result['role'] == 'user'  # Sent as user message to LLM
        assert 'content' in result  # Has content
        assert 'No results found' in result['content']  # Includes tool output

    def test_synthetic_message_contains_original_query(self, parser):
        """Synthetic message should reference the original query for context.
        
        Scenario: Creating a follow-up message for the LLM.
        
        Expected behavior:
        - Synthetic message includes the original query
        - This helps the LLM maintain context across chaining iterations
        - LLM can see what it's trying to accomplish even after multiple steps
        
        This is critical for multi-step chaining: the LLM needs to remember
        what the user originally asked for after several tool calls.
        """
        output = "No results found for 'test'"
        original_query = "What is quantum computing?"
        result = parser.create_synthetic_message("web_search", output, original_query)
        
        assert result is not None
        assert original_query in result['content']  # Original query preserved


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


# ============================================================================
# INTEGRATION TEST: Full Chaining Scenario
# ============================================================================
# 
# This section demonstrates how the chaining mechanism works end-to-end.
# While the tests above validate individual components, this example shows
# the full flow from user query to final answer.
#
# Example: "What's the current weather in Albuquerque?"
#
# Step 1: User submits query
#   -> handle_command("What's the current weather in Albuquerque?")
#
# Step 2: LLM generates response with tool call
#   -> parse_and_execute_llm_response()
#   -> LLM returns: {"tool": "web_search", "arguments": {"query": "weather Albuquerque"}}
#
# Step 3: Tool executes
#   -> tool_executor.execute("web_search", {"query": "weather Albuquerque"})
#   -> Result: "Search results:\n1. Weather.com - URL: https://weather.com/..."
#
# Step 4: Parser analyzes output
#   -> analyze_tool_output("web_search", result, "What's the current weather...")
#   -> Returns: {sufficient: False, suggested_action: "Use web_fetch...", followup_message: "..."}
#
# Step 5: Synthetic message created
#   -> create_synthetic_message("web_search", result, "What's the current weather...")
#   -> Returns: {"role": "user", "content": "The web_search tool returned... Which URL should be fetched next?"}
#
# Step 6: Conversation history updated
#   -> conversation_history.append({"role": "assistant", "content": tool_call_response})
#   -> conversation_history.append(synthetic_msg)
#
# Step 7: Loop continues (iteration 2)
#   -> LLM receives history and generates: {"tool": "web_fetch", "arguments": {"url": "https://weather.com/..."}}
#   -> Tool executes, returns full weather data
#   -> analyze_tool_output("web_fetch", weather_data, ...) returns {sufficient: True}
#   -> Chaining stops, final result returned to user
#
# The loop in handle_command() manages this flow with max_iterations=5 to prevent infinite loops.


class TestMultiStepChainingEdgeCases:
    """Test edge cases that can break the chaining flow."""

    @pytest.fixture
    def parser(self):
        """Create a parser instance for testing."""
        from rich.console import Console
        return ToolCallParser(Console())

    def test_mock_search_results_without_urls_break_chaining(self, parser):
        """Mock results without properly formatted URLs break chaining.
        
        CRITICAL BUG (NOW FIXED): When web_search returned mock results (because the
        actual web_search API/library was not available), the mock output didn't include
        properly formatted "URL: https://..." lines. This caused the chaining to fail because:
        
        1. Old mock format: "Found X results (mock): 1. [Mock] Example result..."
        2. Parser expects: "URL: https://..." format to detect URLs
        3. Without URLs, parser couldn't suggest web_fetch
        4. Chaining stopped prematurely
        
        FIX APPLIED: The web_tools.py now uses the duckduckgo-search library which
        returns proper URLs in the correct format. See:
        - requirements.txt: Added duckduckgo-search>=6.0.0
        - web_tools.py: Rewritten to use duckduckgo_search.DDGS
        
        This test documents what the old broken behavior was.
        """
        # This is what the OLD broken mock_search returned
        old_mock_output = """Web search for 'weather albuquerque'

Found 3 results (mock):
1. [Mock] Example result #1 - Relevant content about your query
2. [Mock] Example result #2 - Additional context
3. [Mock] Example result #3 - Related information
"""
        result = parser.analyze_tool_output("web_search", old_mock_output, "weather in albuquerque")
        
        # Old mock output has no "URL: " format, so parser doesn't detect URLs
        # This would incorrectly mark output as sufficient (even though it's useless mock data)
        # OR not trigger the follow-up fetch
        
        # This test documents the bug that was fixed
        print(f"Old mock result analysis: {result}")
        # Note: The old behavior was broken - this test just documents it

    def test_real_search_results_with_urls_trigger_chaining(self, parser):
        """Real search results with properly formatted URLs should trigger chaining.
        
        This is what the FIXED duckduckgo-search library returns:
        - Search results with "URL: https://..." format
        - Parser detects URLs
        - Parser marks output as INSUFFICIENT
        - Parser suggests web_fetch
        - Chaining continues correctly
        
        Compare this to test_mock_search_results_without_urls_break_chaining
        to understand what was fixed.
        """
        # This is what the FIXED duckduckgo-search library returns
        fixed_output = """Search results for 'weather albuquerque':

1. Weather.com - Current Conditions
   URL: https://weather.com/weather/today/l/USNM0010
   Current temperature, conditions, and forecast for Albuquerque

2. AccuWeather - Albuquerque Forecast
   URL: https://www.accuweather.com/en/us/albuquerque/...
   Detailed hourly and daily forecast for Albuquerque

3. National Weather Service
   URL: https://forecast.gov/albuquerque
   Official NWS forecast and warnings
"""
        result = parser.analyze_tool_output("web_search", fixed_output, "weather in albuquerque")
        
        # Real results with URLs should trigger chaining
        assert result['sufficient'] is False  # Needs more info
        assert result['followup_message'] is not None  # Has follow-up
        assert 'web_fetch' in result.get('suggested_action', '')  # Suggests fetching
