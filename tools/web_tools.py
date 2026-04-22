"""Web tools for search and content fetching."""
import asyncio
from typing import Optional, Dict, Any
from rich.console import Console

from tools.base import Tool


class WebSearchTool(Tool):
    """Tool for searching the web using DuckDuckGo."""

    def __init__(
        self,
        name: str = "web_search",
        description: str = "Search the web using DuckDuckGo. Returns titles, URLs, and snippets.",
        auth_required: bool = False,
        approval_required: bool = False,
        console: Optional[Console] = None
    ):
        super().__init__(
            name=name,
            description=description,
            auth_required=auth_required,
            approval_required=approval_required
        )
        self.console = console or Console()

    async def execute(
        self,
        query: str,
        count: int = 5,
        region: Optional[str] = None,
        safe_search: Optional[str] = None
    ) -> str:
        """
        Execute a web search using the ddgs library (formerly duckduckgo-search).

        Args:
            query: Search query string
            count: Number of results to return (1-10)
            region: Optional region code (e.g., 'us-en', 'uk-en', 'de-de')
            safe_search: SafeSearch level: 'strict', 'moderate', or 'off'

        Returns:
            Formatted search results as string with proper URL format for chaining
        """
        self.console.print(f"[blue]🔍[/blue] Searching for: [bold]{query}[/bold]")

        try:
            # Import the ddgs library (formerly duckduckgo-search)
            from ddgs import DDGS
            
            # Configure parameters
            ddgs_kwargs = {}
            if region:
                ddgs_kwargs['region'] = region
            if safe_search:
                ddgs_kwargs['safesearch'] = safe_search
            
            # Perform search with timeout
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=count, **ddgs_kwargs))
            
            if not results:
                return f"No results found for '{query}'"
            
            # Format results with proper URL format for chaining
            output = f"Search results for '{query}':\n\n"
            for i, item in enumerate(results, 1):
                title = item.get('title', 'No title') if isinstance(item, dict) else str(item)
                url = item.get('href', item.get('url', 'No URL')) if isinstance(item, dict) else 'No URL'
                snippet = item.get('body', item.get('snippet', 'No snippet available')) if isinstance(item, dict) else ''
                
                output += f"[bold]{i}. {title}[/bold]\n"
                output += f"   URL: {url}\n"
                output += f"   {snippet}\n\n"
            
            return output
            
        except ImportError:
            self.console.print("[yellow]⚠️[/yellow] ddgs not installed. Run: pip install ddgs")
            return f"Error: ddgs library not found. Please install it with: pip install ddgs"
        except Exception as e:
            return f"Error performing search: {str(e)}"

    def get_description(self) -> str:
        """Get tool description."""
        return f"""{self.description}

Usage: web_search(query: str, count: int = 5, region: str = None, safe_search: str = None)

Examples:
  - web_search(query="weather in albuquerque")
  - web_search(query="python best practices", count=10)
  - web_search(query="news", region="us-en", safe_search="moderate")

Returns:
  Search results with titles, URLs, and snippets
"""


class WebFetchTool(Tool):
    """Tool for fetching and extracting content from URLs."""

    def __init__(
        self,
        name: str = "web_fetch",
        description: str = "Fetch and extract readable content from a URL. Converts HTML to markdown/text.",
        auth_required: bool = False,
        approval_required: bool = False,
        console: Optional[Console] = None
    ):
        super().__init__(
            name=name,
            description=description,
            auth_required=auth_required,
            approval_required=approval_required
        )
        self.console = console or Console()

    async def execute(
        self,
        url: str,
        extract_mode: str = "markdown",
        max_chars: Optional[int] = None
    ) -> str:
        """
        Fetch and extract content from a URL using the web_fetch library.

        Args:
            url: The URL to fetch
            extract_mode: Extraction mode - 'markdown' or 'text'
            max_chars: Maximum characters to return (truncates when exceeded)

        Returns:
            Extracted content as string
        """
        self.console.print(f"[blue]📥[/blue] Fetching: [bold]{url}[/bold]")

        try:
            # Import the web_fetch library
            from web_fetch import web_fetch as actual_web_fetch
            
            result = actual_web_fetch(
                url=url,
                extract_mode=extract_mode,
                max_chars=max_chars
            )
            
            # Handle both sync and async results
            if asyncio.iscoroutine(result):
                content = await result
            else:
                content = result
            
            if not content:
                return f"No content could be extracted from '{url}'"
            
            return f"Content from {url}:\n\n{content}"
            
        except ImportError:
            self.console.print("[yellow]⚠️[/yellow] web_fetch not installed. Run: pip install web-fetch")
            return f"Error: web_fetch library not found. Please install it with: pip install web-fetch"
        except Exception as e:
            return f"Error fetching content: {str(e)}"

    def get_description(self) -> str:
        """Get tool description."""
        return f"""{self.description}

Usage: web_fetch(url: str, extract_mode: str = "markdown", max_chars: int = None)

Parameters:
  - url: The URL to fetch (required)
  - extract_mode: 'markdown' (default) or 'text'
  - max_chars: Optional maximum characters to return

Examples:
  - web_fetch(url="https://example.com")
  - web_fetch(url="https://example.com/article", extract_mode="text")
  - web_fetch(url="https://example.com", max_chars=2000)

Returns:
  Extracted content in the specified format
"""


# Factory functions for creating tool instances
def create_web_search_tool(console: Optional[Console] = None) -> WebSearchTool:
    """Create a configured WebSearchTool instance."""
    return WebSearchTool(console=console)


def create_web_fetch_tool(console: Optional[Console] = None) -> WebFetchTool:
    """Create a configured WebFetchTool instance."""
    return WebFetchTool(console=console)


def register_web_tools(executor, console: Optional[Console] = None):
    """Register web tools with the tool executor."""
    from core.parser import ToolExecutor

    search_tool = create_web_search_tool(console)
    fetch_tool = create_web_fetch_tool(console)

    executor.register_tool("web_search", search_tool)
    executor.register_tool("web_fetch", fetch_tool)

    return search_tool, fetch_tool
