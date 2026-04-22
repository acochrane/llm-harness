# LLM Response Parser and bash_exec Tool

## Overview

This document describes the structured tool call parsing system and the `bash_exec` tool added to the LLM Harness project.

## Features

### 1. Tool Call Parser (`core/parser.py`)

The `ToolCallParser` class provides multiple parsing strategies to detect and extract tool calls from LLM responses:

#### Supported Formats

**JSON Format (Recommended):**
```json
{
    "tool": "bash_exec",
    "arguments": {
        "command": "ls -la",
        "timeout": 30
    }
}
```

**Markdown Format:**
```
TOOL: bash_exec
ARGS:
  command: ls -la
  timeout: 30
```

**Parentheses Format:**
```
bash_exec(command="ls -la", timeout=30)
```

#### Usage

```python
from core.parser import ToolCallParser

parser = ToolCallParser()

# Parse a response
tool_call = parser.parse_function_call(response_text)

if tool_call:
    print(f"Tool: {tool_call['tool']}")
    print(f"Arguments: {tool_call['arguments']}")
else:
    print("No tool call found")

# Check if response contains a tool call
if parser.is_tool_call(response_text):
    print("This response contains a tool call")
```

### 2. Tool Executor (`core/parser.py`)

The `ToolExecutor` class manages tool registration and execution:

```python
from core.parser import ToolExecutor
from tools.bash_exec import BashExecTool

# Create executor
executor = ToolExecutor()

# Register a tool
bash_tool = BashExecTool()
executor.register_tool("bash_exec", bash_tool)

# Execute a tool call
result = await executor.execute("bash_exec", {"command": "echo hello"})
print(result)

# List available tools
tools = executor.get_available_tools()
```

### 3. bash_exec Tool (`tools/bash_exec.py`)

The `BashExecTool` allows safe execution of shell commands with built-in security controls.

#### Features

- **Command Blocking:** Automatically blocks dangerous commands (rm -rf, mkfs, fork bombs, etc.)
- **Command Whitelisting:** Optional allow-list for specific commands
- **Timeout Protection:** Prevents hanging commands
- **Output Limiting:** Truncates long output to prevent flooding
- **Safe Execution:** Uses subprocess with proper argument handling

#### Usage

```python
from tools.bash_exec import BashExecTool

# Create tool with default settings
tool = BashExecTool()

# Execute a command
result = await tool.execute("ls -la")
print(result)

# With custom timeout
result = await tool.execute("sleep 5", timeout=10)

# Create with restricted commands
restricted_tool = BashExecTool(
    allowed_commands=["ls", "pwd", "echo"],  # Only these commands allowed
    timeout=30
)
```

#### Security Features

**Blocked Commands (by default):**
- `rm -rf /` and variants
- `mkfs` (format disk)
- Fork bombs
- `chmod -R 777 /`
- `chown -R`
- `sudo rm`, `sudo poweroff`, etc.
- `reboot`, `poweroff`, `init 0`, `init 6`

**Customizing Blocked Commands:**
```python
tool = BashExecTool(
    blocked_commands=[
        "rm -rf /",
        "my_dangerous_command",
        # Add custom dangerous patterns
    ]
)
```

## Integration with CLI

The main CLI (`cli/main.py`) now includes:

### Tool Call Detection

When the LLM responds with a tool call, the system automatically:
1. Parses the response to detect the tool and arguments
2. Executes the tool
3. Returns the result

Example flow:
```
User: "List files in /home"
AI: ```json
    {
        "tool": "bash_exec",
        "arguments": {"command": "ls -la /home"}
    }
    ```
[Automatic execution]
Result: [directory listing]
```

### Direct Commands

Use `/exec` for direct command execution:
```
/exec ls -la
/exec pwd
```

### Manual Tool Invocation

Use `/tool` for explicit tool calls:
```
/tool bash_exec command="ls -la"
/tool bash_exec command="echo hello"
```

### Parse Testing

Use `/parse` to test parsing of LLM responses:
```
/parse {"tool": "bash_exec", "arguments": {"command": "ls"}}
```

## Examples

### Example 1: Simple Command Execution

**LLM Response:**
```json
{
    "tool": "bash_exec",
    "arguments": {
        "command": "pwd"
    }
}
```

**Result:**
```
⚡ Executing: pwd
STDOUT:
/home/user/project

Exit code: 0
```

### Example 2: Blocked Command

**LLM Response:**
```json
{
    "tool": "bash_exec",
    "arguments": {
        "command": "rm -rf /tmp/*"
    }
}
```

**Result:**
```
⛔ Command blocked: contains dangerous pattern
```

### Example 3: Complex Command

**LLM Response:**
```json
{
    "tool": "bash_exec",
    "arguments": {
        "command": "find . -name '*.py' -type f | head -10",
        "timeout": 60
    }
}
```

**Result:**
```
⚡ Executing: find . -name '*.py' -type f | head -10
STDOUT:
./main.py
./utils.py
./tests/test_main.py
...

Exit code: 0
```

## Testing

Run the test suite:
```bash
cd /home/lestat/.openclaw/workspace/llm-harness
source .venv/bin/activate
python -m pytest tests/test_parser_and_bash_exec.py -v
```

## API Reference

### ToolCallParser

| Method | Description |
|--------|-------------|
| `parse_json_tool_call(response)` | Parse JSON-formatted tool call |
| `parse_markdown_tool_call(response)` | Parse markdown-formatted tool call |
| `parse_parentheses_tool_call(response)` | Parse parentheses-formatted tool call |
| `parse_function_call(response)` | Auto-detect and parse tool call |
| `is_tool_call(response)` | Check if response contains tool call |
| `format_tool_call_json(tool, args)` | Format tool call as JSON |
| `format_tool_call_markdown(tool, args)` | Format tool call as markdown |

### ToolExecutor

| Method | Description |
|--------|-------------|
| `register_tool(name, tool)` | Register a tool |
| `unregister_tool(name)` | Unregister a tool |
| `execute(tool_name, arguments)` | Execute a tool call |
| `get_available_tools()` | List registered tools |

### BashExecTool

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | "bash_exec" | Tool name |
| `allowed_commands` | List[str] | [] | Command whitelist (empty = all non-blocked) |
| `blocked_commands` | List[str] | [default blocked] | Commands to always block |
| `timeout` | int | 30 | Command timeout in seconds |
| `max_output_length` | int | 10000 | Max output length before truncation |
| `auth_required` | bool | True | Require authentication |
| `approval_required` | bool | False | Require user approval |

| Method | Description |
|--------|-------------|
| `execute(command, timeout, capture_output, shell)` | Execute command |
| `is_command_allowed(command)` | Check if command is allowed |
| `sanitize_command(command)` | Sanitize command string |

## Future Enhancements

- Streaming tool execution for long-running commands
- Interactive command confirmation for dangerous operations
- Tool result caching
- Parallel tool execution
- Additional tool types (file operations, database queries, etc.)
