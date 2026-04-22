"""LLM response parser for detecting and executing tool calls from structured output.

This parser supports multi-step task chaining by analyzing tool outputs and determining
if further action is needed to complete the user's original query.
"""
import json
import re
from typing import Dict, List, Optional, Any, Tuple
from rich.console import Console


class ToolCallParser:
    """Parser for detecting tool calls from LLM responses with multi-step chaining support."""

    def __init__(self, console: Optional[Console] = None):
        self.console = console or Console()

    def parse_json_tool_call(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse a tool call from JSON-formatted response.

        Expected JSON format:
        {
            "tool": "tool_name",
            "arguments": {
                "arg1": "value1",
                "arg2": "value2"
            }
        }
        """
        try:
            # Try to find JSON block in response (with or without language specifier)
            json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                data = json.loads(json_str)
                if 'tool' in data:
                    return data

            # Try to parse entire response as JSON
            data = json.loads(response.strip())
            if 'tool' in data:
                return data

            # Try to find JSON object without code block markers
            json_match = re.search(r'\{.*"tool".*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group(0))
                if 'tool' in data:
                    return data

        except json.JSONDecodeError:
            pass

        return None

    def parse_markdown_tool_call(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse a tool call from markdown-formatted response.

        Expected format:
        TOOL: tool_name
        ARGS:
          arg1: value1
          arg2: value2
        """
        tool_match = re.search(r'TOOL:\s*(\w+)', response, re.IGNORECASE)
        if tool_match:
            tool_name = tool_match.group(1)

            # Extract arguments
            args_match = re.search(r'ARGS:\s*\n([\s\S]*?)(?:\n\n|$)', response)
            args = {}
            if args_match:
                args_text = args_match.group(1)
                # Parse YAML-like arguments
                for line in args_text.strip().split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        key = key.strip()
                        value = value.strip()
                        # Try to convert to proper types
                        if value.isdigit():
                            value = int(value)
                        elif value.replace('.', '').isdigit():
                            value = float(value)
                        elif value.lower() in ('true', 'false'):
                            value = value.lower() == 'true'
                        args[key] = value

            return {
                'tool': tool_name,
                'arguments': args
            }

        return None

    def parse_parentheses_tool_call(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse a tool call from parentheses-formatted response.

        Expected format: tool_name(arg1=value1, arg2=value2)
        """
        match = re.search(r'(\w+)\((.*?)\)', response)
        if match:
            tool_name = match.group(1)
            args_str = match.group(2)

            args = {}
            for arg in args_str.split(','):
                if '=' in arg:
                    key, value = arg.split('=', 1)
                    args[key.strip()] = value.strip().strip('"\'')

            return {
                'tool': tool_name,
                'arguments': args
            }

        return None

    def parse_function_call(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse a function/tool call from various formats.

        Tries multiple parsing strategies:
        1. JSON format (preferred)
        2. Markdown format
        3. Parentheses format

        Args:
            response: The LLM response string

        Returns:
            Dictionary with 'tool' and 'arguments' keys, or None if no tool call found
        """
        # Try JSON first (most reliable for structured output)
        tool_call = self.parse_json_tool_call(response)
        if tool_call:
            return tool_call

        # Try markdown format
        tool_call = self.parse_markdown_tool_call(response)
        if tool_call:
            return tool_call

        # Try parentheses format
        tool_call = self.parse_parentheses_tool_call(response)
        if tool_call:
            return tool_call

        return None

    def is_tool_call(self, response: str) -> bool:
        """Check if response contains a tool call."""
        return self.parse_function_call(response) is not None

    def format_tool_call_json(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Format a tool call as JSON for the LLM."""
        return json.dumps({
            "tool": tool_name,
            "arguments": arguments
        }, indent=2)

    def format_tool_call_markdown(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Format a tool call as markdown for the LLM."""
        lines = [f"TOOL: {tool_name}", "ARGS:"]
        for key, value in arguments.items():
            lines.append(f"  {key}: {value}")
        return '\n'.join(lines)

    def analyze_tool_output(self, tool_name: str, tool_output: str, original_query: str) -> Dict[str, Any]:
        """
        Analyze tool output to determine if further action is needed.

        This method examines the output of a tool execution and determines:
        1. Whether the output is sufficient to answer the original query
        2. If not, what follow-up action should be taken

        Args:
            tool_name: Name of the tool that was executed
            tool_output: The output from the tool execution
            original_query: The user's original query

        Returns:
            Dictionary with:
            - 'sufficient': bool indicating if output is sufficient
            - 'suggested_action': str describing suggested next action (if any)
            - 'followup_message': str to send back to LLM (if further action needed)
        """
        result = {
            'sufficient': True,
            'suggested_action': None,
            'followup_message': None
        }

        # Analyze web_search output
        if tool_name == 'web_search':
            # Check if we got meaningful results
            if 'No results found' in tool_output or 'Error' in tool_output:
                result['sufficient'] = False
                result['suggested_action'] = 'Consider reformulating the search query or trying an alternative approach'
                result['followup_message'] = f"""The web_search tool returned the following output:

{tool_output}

This output does not appear to contain sufficient information to answer the original query: "{original_query}"

Please analyze this result and determine the next best action. Options may include:
- Reformulating the search with different keywords
- Using web_fetch to get more details from a specific URL if one was returned
- Providing a response explaining that information could not be found

What would you like to do next?"""
            else:
                # Check if results contain URLs that might need further fetching
                url_pattern = r'URL:\s*(https?://[^\s\n]+)'
                urls = re.findall(url_pattern, tool_output)
                
                # If we have URLs and some description text (indicates search results with snippets)
                # We assume further fetching may be needed for comprehensive answers
                if urls:
                    # We have URLs, suggest fetching for complete information
                    result['sufficient'] = False
                    result['suggested_action'] = 'Use web_fetch to get full content from relevant URLs'
                    result['followup_message'] = f"""The web_search tool returned the following results:

{tool_output}

The search returned results with URLs. The snippets/descriptions may not contain complete information to fully answer: "{original_query}"

Please analyze these results and:
1. Identify the most relevant URL(s) from the search results
2. Use web_fetch(url="...") to get the full content from the most relevant URL
3. Then provide a comprehensive answer based on the fetched content

Which URL should be fetched next, or would you like to provide a different response?"""

        # Analyze web_fetch output
        elif tool_name == 'web_fetch':
            # Check for specific error patterns (more specific to avoid false positives)
            if ('Error performing fetch' in tool_output or 
                'Error fetching content' in tool_output or 
                'No content could be extracted' in tool_output or
                'could not be fetched' in tool_output or
                tool_output.startswith('Error:')):
                result['sufficient'] = False
                result['suggested_action'] = 'Consider trying a different URL or alternative approach'
                result['followup_message'] = f"""The web_fetch tool returned the following output:

{tool_output}

This output indicates the fetch was not successful. Please consider:
- Trying a different URL
- Using web_search to find alternative sources
- Providing a response explaining the issue

What would you like to do next?"""
            else:
                # Content was fetched, check if it's sufficient
                # For now, assume fetched content is usually sufficient
                result['sufficient'] = True

        # Analyze bash_exec output
        elif tool_name == 'bash_exec':
            # Check for specific error patterns
            if ('Error executing' in tool_output or 
                'command not found' in tool_output or
                'Permission denied' in tool_output or
                'No such file or directory' in tool_output or
                tool_output.startswith('Error:')):
                result['sufficient'] = False
                result['suggested_action'] = 'Consider correcting the command or trying an alternative'
                result['followup_message'] = f"""The bash_exec tool returned the following output:

{tool_output}

This output indicates an error occurred. Please consider:
- Correcting the command syntax
- Trying an alternative command
- Providing a response explaining the issue

What would you like to do next?"""
            else:
                result['sufficient'] = True

        return result

    def create_synthetic_message(self, tool_name: str, tool_output: str, original_query: str) -> Optional[Dict[str, str]]:
        """
        Create a synthetic message to send back to the LLM when further action is needed.

        This constructs a message that provides the LLM with:
        1. The tool output
        2. Context about the original query
        3. Guidance on what to do next

        Args:
            tool_name: Name of the tool that was executed
            tool_output: The output from the tool execution
            original_query: The user's original query

        Returns:
            Dictionary representing a synthetic user message, or None if no followup needed
        """
        analysis = self.analyze_tool_output(tool_name, tool_output, original_query)

        if analysis['sufficient']:
            return None

        return {
            'role': 'user',
            'content': analysis['followup_message']
        }


class ToolExecutor:
    """Executor for tool calls with security checks."""

    def __init__(self, console: Optional[Console] = None):
        self.console = console or Console()
        self.tools: Dict[str, Any] = {}

    def register_tool(self, name: str, tool: Any):
        """Register a tool for execution."""
        self.tools[name] = tool
        self.console.print(f"[green]✓[/green] Registered tool: {name}")

    def unregister_tool(self, name: str):
        """Unregister a tool."""
        if name in self.tools:
            del self.tools[name]
            self.console.print(f"[yellow]✗[/yellow] Unregistered tool: {name}")

    async def execute(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """
        Execute a tool call.

        Args:
            tool_name: Name of the tool to execute
            arguments: Arguments to pass to the tool

        Returns:
            Tool execution result as string
        """
        if tool_name not in self.tools:
            return f"Error: Tool '{tool_name}' not found"

        tool = self.tools[tool_name]

        try:
            # Validate required arguments before execution
            import inspect
            sig = inspect.signature(tool.execute)
            required_params = []
            for param_name, param in sig.parameters.items():
                if param_name == 'self':
                    continue
                if param.default == inspect.Parameter.empty and param_name not in arguments:
                    required_params.append(param_name)
            
            if required_params:
                missing = ', '.join(required_params)
                return f"Error: Missing required arguments for {tool_name}: {missing}"

            # Execute the tool
            if inspect.iscoroutinefunction(tool.execute):
                result = await tool.execute(**arguments)
            else:
                result = tool.execute(**arguments)

            return str(result)
        except TypeError as e:
            # Handle missing argument errors gracefully
            if "missing" in str(e) and "required positional argument" in str(e):
                # Extract the missing argument name from the error
                import re
                match = re.search(r"'(\w+)'", str(e))
                if match:
                    missing_arg = match.group(1)
                    return f"Error: Missing required argument '{missing_arg}' for {tool_name}. Please provide this argument."
            return f"Error executing tool: {str(e)}"
        except Exception as e:
            return f"Error executing tool: {str(e)}"

    def get_available_tools(self) -> List[str]:
        """Get list of registered tool names."""
        return list(self.tools.keys())
