# Agent Instructions

## Development Environment
This project uses Python with the Anthropic SDK.

## Commands
- `pip install -r requirements.txt` - Install dependencies
- `python -m pytest` - Run all tests

### Application Commands
- `python chat.py` - Simple chat interface with Claude
- `python read.py` - Chat with file reading capabilities
- `python list_files.py` - Chat with file listing and reading capabilities
- `python bash_tool.py` - Chat with file operations and bash command execution
- `python edit_tool.py` - Chat with full file operations (read, list, edit, bash)
- `python code_search_tool.py` - Chat with code search capabilities

### Verbose Logging
All Python applications support a `--verbose` flag for detailed execution logging:
- `python chat.py --verbose` - Enable verbose logging for debugging
- `python read.py --verbose` - See detailed tool execution and API calls
- `python edit_tool.py --verbose` - Debug file operations and tool usage

## Architecture
- **Environment**: Python 3.10+
- **Shell**: Includes Git and standard Python toolchain
- **Structure**: Chat application with terminal interface to Claude via Anthropic API

## Code Style Guidelines
- Follow PEP 8 conventions
- Use standard Git workflows
- Use `dataclasses` for structured data (e.g., `ToolDefinition`)

## Troubleshooting

### Verbose Logging
When debugging issues with the chat applications, use the `--verbose` flag to get detailed execution logs:

```bash
python edit_tool.py --verbose
```

**What verbose logging shows:**
- API calls to Claude (model, timing, success/failure)
- Tool execution details (which tools are called, input parameters, results)
- File operations (reading, writing, listing files with sizes/counts)
- Bash command execution (commands run, output, errors)
- Conversation flow (message processing, content blocks)
- Error details

**Log output locations:**
- **Verbose mode**: Detailed logs go to stderr
- **Normal mode**: Only essential output goes to stdout

**Common troubleshooting scenarios:**
- **API failures**: Check verbose logs for authentication errors or rate limits
- **Tool failures**: See exactly which tool failed and why (file not found, permission errors)
- **Unexpected responses**: View full conversation flow and Claude's reasoning
- **Performance issues**: See API call timing and response sizes

### Environment Issues
- Ensure `ANTHROPIC_API_KEY` environment variable is set
- Run `pip install -r requirements.txt` to ensure dependencies are installed
- Make sure you're using Python 3.10 or later

## Notes
- Requires ANTHROPIC_API_KEY environment variable to be set
- Chat application provides a simple terminal interface to Claude
- Use ctrl-c to quit the chat session
