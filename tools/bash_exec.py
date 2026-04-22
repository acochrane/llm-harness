"""Bash execution tool for running shell commands safely."""
import subprocess
import shlex
import asyncio
from typing import Dict, Optional, List
from rich.console import Console

from tools.base import Tool


class BashExecTool(Tool):
    """Tool for executing arbitrary shell commands with safety controls."""

    def __init__(
        self,
        name: str = "bash_exec",
        description: str = "Execute arbitrary shell commands (bash/sh)",
        allowed_commands: Optional[List[str]] = None,
        blocked_commands: Optional[List[str]] = None,
        timeout: int = 30,
        max_output_length: int = 10000,
        auth_required: bool = True,
        approval_required: bool = False,
        console: Optional[Console] = None
    ):
        super().__init__(
            name=name,
            description=description,
            auth_required=auth_required,
            approval_required=approval_required
        )
        self.allowed_commands = allowed_commands or []
        self.blocked_commands = blocked_commands or self._default_blocked_commands()
        self.timeout = timeout
        self.max_output_length = max_output_length
        self.console = console or Console()

    def _default_blocked_commands(self) -> List[str]:
        """Return list of dangerous commands that should always be blocked."""
        return [
            'rm -rf /',
            'rm -rf /*',
            'mkfs',
            'dd if=',
            ':(){:|:&};:',  # fork bomb
            'chmod -R 777 /',
            'chown -R',
            'sudo rm',
            'sudo poweroff',
            'sudo shutdown',
            'reboot',
            'poweroff',
            'init 0',
            'init 6'
        ]

    async def is_command_allowed(self, command: str) -> bool:
        """
        Check if a command is allowed to execute.

        Args:
            command: The command string to check

        Returns:
            True if command is allowed, False otherwise
        """
        # Check blocked commands first
        for blocked in self.blocked_commands:
            if blocked in command.lower():
                self.console.print(f"[red]⛔[/red] Command blocked: contains dangerous pattern '{blocked}'")
                return False

        # If allowed_commands is empty, allow all (after blocked check)
        if not self.allowed_commands:
            return True

        # Check if command matches any allowed command
        # Support wildcards and partial matching
        for allowed in self.allowed_commands:
            if allowed in command or command.startswith(allowed):
                return True

        # If explicit allow list exists and command not in it, block
        return False

    def sanitize_command(self, command: str) -> str:
        """
        Sanitize command string for safe execution.

        Args:
            command: Raw command string

        Returns:
            Sanitized command string
        """
        # Remove potential command injection patterns
        dangerous_patterns = [
            r';\s*$',           # trailing semicolon
            r'\|\s*$',          # trailing pipe
            r'`.*`',            # backticks
            r'\$\(',            # command substitution
            r'&&',              # command chaining
            r'\|\|',            # OR chaining
            r'>\s*/',           # redirect to root
            r'>\s*~',           # redirect to home
        ]

        import re
        for pattern in dangerous_patterns:
            command = re.sub(pattern, '', command)

        return command.strip()

    async def execute(
        self,
        command: str,
        timeout: Optional[int] = None,
        capture_output: bool = True,
        shell: bool = False
    ) -> str:
        """
        Execute a shell command safely.

        Args:
            command: The shell command to execute
            timeout: Command timeout in seconds (default: self.timeout)
            capture_output: Whether to capture stdout/stderr
            shell: Whether to run in shell mode (use with caution!)

        Returns:
            Command output as string
        """
        # Use provided timeout or default
        cmd_timeout = timeout or self.timeout

        # Sanitize command
        command = self.sanitize_command(command)

        if not command:
            return "Error: Empty command"

        # Check if command is allowed
        if not await self.is_command_allowed(command):
            return f"Error: Command not allowed. Allowed commands: {self.allowed_commands or 'all (non-blocked)'}"

        self.console.print(f"[blue]⚡[/blue] Executing: {command}")

        try:
            # Use shell=True only if explicitly requested and command is safe
            use_shell = shell or ' | ' in command or '>' in command or '&' in command

            if use_shell:
                # Additional validation for shell commands
                if not await self.is_command_allowed(command):
                    return "Error: Shell command blocked for safety"

                process = await asyncio.create_subprocess_shell(
                    command,
                    stdout=asyncio.subprocess.PIPE if capture_output else None,
                    stderr=asyncio.subprocess.PIPE if capture_output else None,
                    cwd=self.console.file_path if hasattr(self.console, 'file_path') else None
                )
            else:
                # Safer: split command and run without shell
                try:
                    cmd_parts = shlex.split(command)
                except ValueError as e:
                    return f"Error: Invalid command syntax - {str(e)}"

                process = await asyncio.create_subprocess_exec(
                    *cmd_parts,
                    stdout=asyncio.subprocess.PIPE if capture_output else None,
                    stderr=asyncio.subprocess.PIPE if capture_output else None,
                    cwd=self.console.file_path if hasattr(self.console, 'file_path') else None
                )

            # Wait for completion with timeout
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=cmd_timeout
                )

                # Decode output
                stdout_str = stdout.decode('utf-8', errors='replace') if stdout else ''
                stderr_str = stderr.decode('utf-8', errors='replace') if stderr else ''

                # Truncate if too long
                if len(stdout_str) > self.max_output_length:
                    stdout_str = stdout_str[:self.max_output_length] + f"\n... [truncated, {len(stdout_str)} chars]"
                if len(stderr_str) > self.max_output_length:
                    stderr_str = stderr_str[:self.max_output_length] + f"\n... [truncated, {len(stderr_str)} chars]"

                # Format result
                result = ""
                if stdout_str:
                    result += f"STDOUT:\n{stdout_str}\n"
                if stderr_str:
                    result += f"STDERR:\n{stderr_str}\n"
                if not result:
                    result = "Command executed (no output)"

                # Add exit code
                result += f"\nExit code: {process.returncode}"

                return result

            except asyncio.TimeoutError:
                # Kill the process on timeout
                process.kill()
                await process.wait()
                return f"Error: Command timed out after {cmd_timeout} seconds"

        except FileNotFoundError:
            return f"Error: Command not found - {command.split()[0] if command else 'empty'}"
        except PermissionError:
            return "Error: Permission denied"
        except Exception as e:
            return f"Error executing command: {str(e)}"

    def get_description(self) -> str:
        """Get tool description with usage examples."""
        return f"""{self.description}

Usage: bash_exec(command: str, timeout: int = 30)

Examples:
  - bash_exec("ls -la")
  - bash_exec("pwd", timeout=10)
  - bash_exec("echo 'Hello World'")

Safety:
  - Blocked dangerous commands: rm -rf /, mkfs, fork bombs, etc.
  - Command whitelist support
  - Timeout protection (default: 30s)
  - Output length limits
"""


def create_bash_exec_tool(
    allowed_commands: Optional[List[str]] = None,
    blocked_commands: Optional[List[str]] = None,
    timeout: int = 30,
    console: Optional[Console] = None
) -> BashExecTool:
    """
    Factory function to create a configured BashExecTool.

    Args:
        allowed_commands: List of allowed commands (empty = all non-blocked)
        blocked_commands: List of commands to always block
        timeout: Default timeout in seconds
        console: Rich console for output

    Returns:
        Configured BashExecTool instance
    """
    return BashExecTool(
        allowed_commands=allowed_commands,
        blocked_commands=blocked_commands,
        timeout=timeout,
        console=console
    )
