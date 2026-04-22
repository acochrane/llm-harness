"""Base tool class and interface."""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class Tool(ABC):
    """Base tool class with authorization support."""

    def __init__(
        self,
        name: str,
        description: str,
        auth_required: bool = True,
        approval_required: bool = False,
    ):
        self.name = name
        self.description = description
        self.auth_required = auth_required
        self.approval_required = approval_required

    @abstractmethod
    async def execute(self, *args, **kwargs) -> Any:
        """Execute the tool."""
        pass

    async def validate(self, user: Optional[str] = None) -> bool:
        """Validate user has access to this tool."""
        # Override in subclasses if needed
        return True

    def get_description(self) -> str:
        """Get tool description."""
        return self.description


class CommandTool(Tool):
    """Base class for command execution tools."""

    def __init__(
        self,
        name: str,
        description: str,
        allowed_commands: Optional[list] = None,
        **kwargs
    ):
        super().__init__(name, description, **kwargs)
        self.allowed_commands = allowed_commands or []

    async def validate(self, user: Optional[str] = None) -> bool:
        """Validate user access to command tool."""
        # Basic validation
        if self.auth_required:
            return user is not None
        return True

    async def is_command_allowed(self, command: str) -> bool:
        """Check if command is in allowed list."""
        if not self.allowed_commands:
            return True
        return command in self.allowed_commands

    async def execute(self, command: str, timeout: int = 30, **kwargs) -> str:
        """Execute shell command safely."""
        import subprocess
        import shlex

        if not await self.is_command_allowed(command):
            raise PermissionError(f"Command '{command}' is not allowed")

        try:
            process = subprocess.run(
                shlex.split(command),
                capture_output=True,
                text=True,
                timeout=timeout,
                **kwargs
            )
            return process.stdout + process.stderr
        except subprocess.TimeoutExpired:
            return f"Error: Command timed out after {timeout} seconds"
        except Exception as e:
            return f"Error: {str(e)}"


class FileOpsTool(Tool):
    """File operations tool."""

    def __init__(
        self,
        name: str = "file_ops",
        description: str = "File system operations (read, write, list files)",
        auth_required: bool = True,
        **kwargs
    ):
        super().__init__(name, description, auth_required, **kwargs)

    async def validate(self, user: Optional[str] = None) -> bool:
        """Validate user access."""
        if self.auth_required:
            return user is not None
        return True

    async def read_file(self, file_path: str) -> str:
        """Read file content."""
        with open(file_path, 'r') as f:
            return f.read()

    async def write_file(self, file_path: str, content: str) -> None:
        """Write content to file."""
        with open(file_path, 'w') as f:
            f.write(content)

    async def list_files(self, directory: str = '.') -> str:
        """List files in directory."""
        import os
        files = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                files.append(item)
            elif os.path.isdir(item_path):
                files.append(f"{item}/")
        return '\n'.join(files)

    async def execute(self, action: str, path: str = '', **kwargs) -> str:
        """Execute file operation."""
        action = action.lower()

        if action == 'read':
            return await self.read_file(path)
        elif action == 'write':
            content = kwargs.get('content', '')
            await self.write_file(path, content)
            return f"Written to {path}"
        elif action == 'list':
            return await self.list_files(path)
        else:
            return f"Unknown action: {action}"


class WebSearchTool(Tool):
    """Web search tool."""

    def __init__(
        self,
        name: str = "web_search",
        description: str = "Search the web for information",
        auth_required: bool = False,
        **kwargs
    ):
        super().__init__(name, description, auth_required, **kwargs)

    async def execute(self, query: str, count: int = 5) -> str:
        """Execute web search."""
        # For now, return a mock response
        # In production, integrate with actual search API
        result = f"Web search for '{query}'\n\n"
        result += f"Found {count} results:\n"
        result += "1. Example result #1 - Relevant content about your query\n"
        result += "2. Example result #2 - Additional context\n"
        result += "3. Example result #3 - Related information\n"
        result += "4. Example result #4 - Supporting details\n"
        result += "5. Example result #5 - Summary information\n"
        return result