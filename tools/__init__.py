"""Tools module for LLM harness."""
from tools.base import Tool, CommandTool, FileOpsTool, WebSearchTool
from tools.bash_exec import BashExecTool, create_bash_exec_tool
from tools.web_tools import (
    WebSearchTool as WebSearchToolNew,
    WebFetchTool,
    create_web_search_tool,
    create_web_fetch_tool,
    register_web_tools
)

__all__ = [
    'Tool',
    'CommandTool',
    'FileOpsTool',
    'WebSearchTool',
    'BashExecTool',
    'create_bash_exec_tool',
    # Web tools
    'WebSearchToolNew',
    'WebFetchTool',
    'create_web_search_tool',
    'create_web_fetch_tool',
    'register_web_tools'
]