# Multi-Step Task Chaining Implementation

## Overview

This document describes the implementation of multi-step task chaining in the LLM harness. The system now automatically analyzes tool outputs and determines if further action is needed to complete the user's original query.

## Problem Statement

The previous implementation had the following issues:

1. **No output analysis**: After a tool call (like `web_search`) returned output, the parser didn't analyze whether the output was sufficient
2. **No follow-up mechanism**: The system didn't create synthetic messages to request further action from the LLM
3. **Single-step only**: Users had to manually initiate follow-up actions instead of having the system chain them automatically

## Solution

The implementation adds the following capabilities:

### 1. Enhanced Parser (`core/parser.py`)

#### New Methods in `ToolCallParser`:

- **`analyze_tool_output(tool_name, tool_output, original_query)`**: Analyzes the output of a tool execution to determine:
  - Whether the output is sufficient to answer the original query
  - What follow-up action should be taken if needed
  - Returns a dictionary with `sufficient`, `suggested_action`, and `followup_message`

- **`create_synthetic_message(tool_name, tool_output, original_query)`**: Creates a synthetic user message to send back to the LLM when further action is needed, containing:
  - The tool output
  - Context about the original query
  - Guidance on what to do next

### 2. Enhanced Command Loop (`cli/main.py`)

#### Key Changes:

- **Modified `parse_and_execute_llm_response()`**: Now returns a tuple of `(parsed, result, synthetic_message)` where `synthetic_message` is a message to send back to the LLM if further action is needed

- **Modified `handle_command()`**: Implements a chaining loop that:
  1. Sends the user's query to the LLM
  2. Parses and executes any tool calls
  3. Analyzes the tool output
  4. If more action is needed, creates a synthetic message and feeds it back to the LLM
  5. Repeats until a final answer is produced or max iterations (5) is reached

- **Enhanced System Prompt**: New system prompt (`get_enhanced_system_prompt()`) that:
  - Guides the LLM on multi-step workflows
  - Provides specific instructions for different tool types
  - Emphasizes self-correction and complete answers

## How It Works

### Example Flow: Web Search → Web Fetch

1. **User Query**: "What are the latest developments in quantum computing?"

2. **LLM Response**: Tool call to `web_search(query="latest developments quantum computing", count=5)`

3. **Tool Execution**: Returns search results with snippets

4. **Analysis**: Parser detects that snippets exist but full content is needed

5. **Synthetic Message**: Created with:
   ```
   The web_search tool returned the following results:
   [search results...]
   
   The search returned results with URLs and snippets, but the snippets may not contain complete information.
   
   Please analyze these results and use web_fetch to get the full content from the most relevant URL.
   ```

6. **LLM Response**: Tool call to `web_fetch(url="https://example.com/quantum", extract_mode="markdown")`

7. **Tool Execution**: Returns full article content

8. **Analysis**: Parser detects that fetched content is sufficient

9. **Final Answer**: LLM synthesizes the information and provides a comprehensive answer

### Tool-Specific Analysis Rules

#### web_search:
- If "No results found" or "Error" → suggests reformulating search
- If results have URLs but snippets suggest more detail → suggests using web_fetch
- Otherwise → considers output sufficient

#### web_fetch:
- If "Error" or "No content could be extracted" → suggests trying different URL
- Otherwise → considers output sufficient

#### bash_exec:
- If "Error" or "command not found" → suggests correcting command
- Otherwise → considers output sufficient

## Configuration

### Maximum Iterations

The system has a built-in limit to prevent infinite loops:

```python
max_iterations = 5
```

This can be adjusted in `cli/main.py` if needed.

### System Prompt

The enhanced system prompt is defined in `get_enhanced_system_prompt()` function and includes:

- Tool usage instructions
- Multi-step chaining guidelines
- Self-correction rules
- Tool-specific advice

## Testing

### Manual Testing

1. **Basic search**: Try a query that requires follow-up:
   ```
   What are the features of the latest Python version?
   ```

2. **Direct tool call**: Use `/parse` to test parsing:
   ```
   /parse Here are search results for "Python 3.12 features":
   1. Python 3.12 Released - https://python.org/3.12
      URL: https://python.org/3.12
      Snippet: Major new features include...
   ```

3. **Multi-step flow**: Start a conversation that should trigger chaining:
   ```
   Find information about recent AI breakthroughs and summarize the key papers
   ```

### Expected Behavior

- Tool outputs should be analyzed automatically
- Synthetic messages should be generated when follow-up is needed
- The LLM should be able to chain multiple tool calls
- Final answers should be comprehensive

## Future Enhancements

Potential improvements:

1. **Configurable analysis rules**: Allow users to customize how tool outputs are analyzed
2. **Smart URL selection**: Automatically select the best URL from search results
3. **Parallel execution**: Execute multiple independent tool calls simultaneously
4. **Tool output caching**: Cache fetched content to avoid redundant calls
5. **Custom tool support**: Easier integration of new tools with analysis rules

## Files Modified

- `core/parser.py`: Added `analyze_tool_output()` and `create_synthetic_message()` methods
- `cli/main.py`: 
  - Updated `parse_and_execute_llm_response()` to return synthetic messages
  - Updated `handle_command()` to implement chaining loop
  - Added `get_enhanced_system_prompt()` function
  - Updated function signature to accept `config` parameter

## Dependencies

No new external dependencies required. All changes use existing libraries.
