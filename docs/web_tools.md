# Web Tools for LLM Harness

This document describes the web tools integration for the LLM Harness, providing web search and content fetching capabilities.

## Overview

The web tools module provides two main tools:

1. **web_search** - Search the web using DuckDuckGo
2. **web_fetch** - Fetch and extract content from URLs

These tools integrate with the OpenClaw environment's web_search and web_fetch functions when available, with mock fallback for testing.

## Installation

No additional installation required. The tools are part of the `tools` module in the LLM Harness.

## Usage

### web_search

Search the web using DuckDuckGo and return formatted results with titles, URLs, and snippets.

#### Parameters

- `query` (str, required): The search query string
- `count` (int, optional): Number of results to return (default: 5, max: 10)
- `region` (str, optional): Region code (e.g., 'us-en', 'uk-en', 'de-de')
- `safe_search` (str, optional): SafeSearch level - 'strict', 'moderate', or 'off'

#### Examples

```python
# Direct tool execution
await executor.execute("web_search", {"query": "weather in albuquerque"})
await executor.execute("web_search", {"query": "python best practices", "count": 10})
await executor.execute("web_search", {"query": "news", "region": "us-en", "safe_search": "moderate"})
```

#### Output Format

```
Search results for 'weather in albuquerque':

1. [Title of first result]
   URL: https://example.com/weather
   Snippet text describing the result...

2. [Title of second result]
   URL: https://example.com/forecast
   Snippet text describing the result...
```

### web_fetch

Fetch and extract readable content from a URL, converting HTML to markdown or plain text.

#### Parameters

- `url` (str, required): The URL to fetch
- `extract_mode` (str, optional): Extraction mode - 'markdown' (default) or 'text'
- `max_chars` (int, optional): Maximum characters to return (truncates when exceeded)

#### Examples

```python
# Direct tool execution
await executor.execute("web_fetch", {"url": "https://example.com"})
await executor.execute("web_fetch", {"url": "https://example.com/article", "extract_mode": "text"})
await executor.execute("web_fetch", {"url": "https://example.com", "max_chars": 2000})
```

#### Output Format

```
Content from https://example.com:

# Page Title

This is the extracted content from the webpage...
```

## Integration with Tool Executor

The web tools are automatically registered when you initialize the tool executor:

```python
from core.parser import ToolExecutor
from cli.main import init_tools

# Initialize tools (includes web_search and web_fetch)
executor = init_tools()

# Available tools will include:
# - bash_exec
# - web_search
# - web_fetch
```

## Manual Registration

If you need to manually register web tools:

```python
from core.parser import ToolExecutor
from tools.web_tools import register_web_tools

executor = ToolExecutor()
register_web_tools(executor)
```

## Integration with OpenClaw Environment

When running within an OpenClaw session, the tools automatically use the available `web_search` and `web_fetch` functions. The tools attempt to import from:

1. `web_search` and `web_fetch` modules (direct imports)
2. `openclaw.tools.web_search` and `openclaw.tools.web_fetch` (alternative path)

If neither is available, the tools fall back to mock responses for testing purposes.

## Testing

Run the web tools test suite:

```bash
cd /home/lestat/.openclaw/workspace/llm-harness
.venv/bin/python tests/test_web_tools.py
```

This test demonstrates:
1. Tool registration
2. Web search execution
3. URL extraction from search results
4. Web fetch execution

## Modularity

The web tools are designed to be modular:

- **tools/web_tools.py** - Main tool implementations
- **tools/__init__.py** - Exports web tools
- **cli/main.py** - Registers tools during initialization
- **core/parser.py** - Tool executor (unchanged)

This allows adding new tools without modifying core functionality.

## Security Considerations

- Both tools have `auth_required=False` by default
- No dangerous command execution
- Input sanitization is handled by the underlying web_search/web_fetch functions
- Rate limiting should be implemented at the OpenClaw session level

## Future Enhancements

Potential improvements:

1. Add caching for search results and fetched content
2. Support for additional search engines
3. Batch fetching for multiple URLs
4. Content filtering and summarization
5. PDF and document extraction

## Troubleshooting

### "web_search module not found"

This error occurs when the OpenClaw web_search function is not available. In this case, the tool falls back to mock results. To use real search:

1. Ensure you're running within an OpenClaw session
2. Verify the web_search tool is available in your environment
3. Check that the session has internet access

### "No content could be extracted"

This may occur if:
- The URL is inaccessible
- The content type is not supported (only HTML is extracted)
- The page uses JavaScript rendering (web_fetch extracts static HTML)

Try:
- Using `extract_mode="text"` instead of "markdown"
- Checking the URL is valid and accessible
- Reducing `max_chars` if content is very large

## API Reference

### WebSearchTool Class

```python
class WebSearchTool(Tool):
    async def execute(self, query: str, count: int = 5, 
                      region: str = None, safe_search: str = None) -> str
```

### WebFetchTool Class

```python
class WebFetchTool(Tool):
    async def execute(self, url: str, extract_mode: str = "markdown",
                      max_chars: int = None) -> str
```

### Factory Functions

```python
def create_web_search_tool(console: Console = None) -> WebSearchTool
def create_web_fetch_tool(console: Console = None) -> WebFetchTool
def register_web_tools(executor, console: Console = None) -> Tuple[WebSearchTool, WebFetchTool]
```
