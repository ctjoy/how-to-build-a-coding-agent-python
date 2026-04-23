import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from typing import Callable

import anthropic

MODEL = "claude-opus-4-6"


@dataclass
class ToolDefinition:
    name: str
    description: str
    input_schema: dict
    function: Callable[[dict], tuple[str, Exception | None]]


def read_file(input: dict) -> tuple[str, Exception | None]:
    path = input.get("path", "")
    print(f"Reading file: {path}", file=sys.stderr)
    try:
        with open(path, "r") as f:
            content = f.read()
        print(f"Successfully read file {path} ({len(content)} bytes)", file=sys.stderr)
        return content, None
    except Exception as e:
        print(f"Failed to read file {path}: {e}", file=sys.stderr)
        return "", e


def list_files(input: dict) -> tuple[str, Exception | None]:
    directory = input.get("path", "") or "."
    print(f"Listing files in directory: {directory}", file=sys.stderr)
    try:
        files = []
        for root, dirs, filenames in os.walk(directory):
            dirs[:] = [d for d in dirs if d != ".devenv"]
            for d in sorted(dirs):
                rel = os.path.relpath(os.path.join(root, d), directory)
                files.append(rel + "/")
            for f in sorted(filenames):
                rel = os.path.relpath(os.path.join(root, f), directory)
                files.append(rel)
        result = json.dumps(sorted(files))
        print(f"Successfully listed {len(files)} files/directories in {directory}", file=sys.stderr)
        return result, None
    except Exception as e:
        print(f"Failed to list files in {directory}: {e}", file=sys.stderr)
        return "", e


def bash(input: dict) -> tuple[str, Exception | None]:
    command = input.get("command", "")
    print(f"Executing bash command: {command}", file=sys.stderr)
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        output = (result.stdout + result.stderr).strip()
        if result.returncode != 0:
            print(f"Bash command failed: {command}", file=sys.stderr)
            return f"Command failed with error: exit code {result.returncode}\nOutput: {output}", None
        print(f"Bash command executed successfully, output length: {len(output)} chars", file=sys.stderr)
        return output, None
    except Exception as e:
        print(f"Bash command exception: {e}", file=sys.stderr)
        return "", e


def edit_file(input: dict) -> tuple[str, Exception | None]:
    path = input.get("path", "")
    old_str = input.get("old_str", "")
    new_str = input.get("new_str", "")

    if not path or old_str == new_str:
        print("EditFile failed: invalid input parameters", file=sys.stderr)
        return "", Exception("invalid input parameters")

    print(f"Editing file: {path} (replacing {len(old_str)} chars with {len(new_str)} chars)", file=sys.stderr)

    if not os.path.exists(path):
        if old_str == "":
            return _create_new_file(path, new_str)
        return "", Exception(f"file not found: {path}")

    try:
        with open(path, "r") as f:
            content = f.read()
    except Exception as e:
        print(f"Failed to read file {path}: {e}", file=sys.stderr)
        return "", e

    # Special case: if old_str is empty, append to the file
    if old_str == "":
        new_content = content + new_str
    else:
        count = content.count(old_str)
        if count == 0:
            print(f"EditFile failed: old_str not found in file {path}", file=sys.stderr)
            return "", Exception("old_str not found in file")
        if count > 1:
            print(f"EditFile failed: old_str found {count} times in file {path}, must be unique", file=sys.stderr)
            return "", Exception(f"old_str found {count} times in file, must be unique")
        new_content = content.replace(old_str, new_str, 1)

    try:
        with open(path, "w") as f:
            f.write(new_content)
        print(f"Successfully edited file {path}", file=sys.stderr)
        return "OK", None
    except Exception as e:
        print(f"Failed to write file {path}: {e}", file=sys.stderr)
        return "", e


def _create_new_file(file_path: str, content: str) -> tuple[str, Exception | None]:
    print(f"Creating new file: {file_path} ({len(content)} bytes)", file=sys.stderr)
    directory = os.path.dirname(file_path)
    if directory and directory != ".":
        print(f"Creating directory: {directory}", file=sys.stderr)
        try:
            os.makedirs(directory, exist_ok=True)
        except Exception as e:
            print(f"Failed to create directory {directory}: {e}", file=sys.stderr)
            return "", Exception(f"failed to create directory: {e}")

    try:
        with open(file_path, "w") as f:
            f.write(content)
        print(f"Successfully created file {file_path}", file=sys.stderr)
        return f"Successfully created file {file_path}", None
    except Exception as e:
        print(f"Failed to create file {file_path}: {e}", file=sys.stderr)
        return "", Exception(f"failed to create file: {e}")


READ_FILE_DEFINITION = ToolDefinition(
    name="read_file",
    description="Read the contents of a given relative file path. Use this when you want to see what's inside a file. Do not use this with directory names.",
    input_schema={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "The relative path of a file in the working directory.",
            }
        },
        "required": ["path"],
    },
    function=read_file,
)

LIST_FILES_DEFINITION = ToolDefinition(
    name="list_files",
    description="List files and directories at a given path. If no path is provided, lists files in the current directory.",
    input_schema={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Optional relative path to list files from. Defaults to current directory if not provided.",
            }
        },
        "required": [],
    },
    function=list_files,
)

BASH_DEFINITION = ToolDefinition(
    name="bash",
    description="Execute a bash command and return its output. Use this to run shell commands.",
    input_schema={
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The bash command to execute.",
            }
        },
        "required": ["command"],
    },
    function=bash,
)

EDIT_FILE_DEFINITION = ToolDefinition(
    name="edit_file",
    description=(
        "Make edits to a text file.\n\n"
        "Replaces 'old_str' with 'new_str' in the given file. 'old_str' and 'new_str' MUST be different from each other.\n\n"
        "If the file specified with path doesn't exist, it will be created.\n"
    ),
    input_schema={
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "The path to the file",
            },
            "old_str": {
                "type": "string",
                "description": "Text to search for - must match exactly and must only have one match exactly",
            },
            "new_str": {
                "type": "string",
                "description": "Text to replace old_str with",
            },
        },
        "required": ["path", "old_str", "new_str"],
    },
    function=edit_file,
)


class Agent:
    def __init__(self, client: anthropic.Anthropic, tools: list[ToolDefinition], verbose: bool = False):
        self.client = client
        self.tools = tools
        self.verbose = verbose

    def run(self):
        conversation = []

        if self.verbose:
            print("Starting chat session with tools enabled", file=sys.stderr)
        print("Chat with Claude (use 'ctrl-c' to quit)")

        while True:
            print("\033[94mYou\033[0m: ", end="", flush=True)
            try:
                user_input = input()
            except (EOFError, KeyboardInterrupt):
                if self.verbose:
                    print("\nUser input ended, exiting chat loop", file=sys.stderr)
                break

            if not user_input:
                if self.verbose:
                    print("Skipping empty message", file=sys.stderr)
                continue

            if self.verbose:
                print(f"User input received: {user_input!r}", file=sys.stderr)

            conversation.append({"role": "user", "content": user_input})

            if self.verbose:
                print(f"Sending message to Claude, conversation length: {len(conversation)}", file=sys.stderr)

            message = self.run_inference(conversation)
            conversation.append({"role": "assistant", "content": message.content})

            while True:
                tool_results = []
                has_tool_use = False

                if self.verbose:
                    print(f"Processing {len(message.content)} content blocks from Claude", file=sys.stderr)

                for block in message.content:
                    if block.type == "text":
                        print(f"\033[93mClaude\033[0m: {block.text}")
                    elif block.type == "tool_use":
                        has_tool_use = True
                        if self.verbose:
                            print(f"Tool use detected: {block.name} with input: {block.input}", file=sys.stderr)
                        print(f"\033[96mtool\033[0m: {block.name}({block.input})")

                        tool_result = ""
                        tool_error = None
                        tool_found = False

                        for tool in self.tools:
                            if tool.name == block.name:
                                if self.verbose:
                                    print(f"Executing tool: {tool.name}", file=sys.stderr)
                                tool_result, tool_error = tool.function(block.input)
                                print(f"\033[92mresult\033[0m: {tool_result}")
                                if tool_error:
                                    print(f"\033[91merror\033[0m: {tool_error}")
                                if self.verbose:
                                    if tool_error:
                                        print(f"Tool execution failed: {tool_error}", file=sys.stderr)
                                    else:
                                        print(f"Tool execution successful, result length: {len(tool_result)} chars", file=sys.stderr)
                                tool_found = True
                                break

                        if not tool_found:
                            tool_error = Exception(f"tool '{block.name}' not found")
                            print(f"\033[91merror\033[0m: {tool_error}")

                        if tool_error:
                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": str(tool_error),
                                "is_error": True,
                            })
                        else:
                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": tool_result,
                            })

                if not has_tool_use:
                    break

                if self.verbose:
                    print(f"Sending {len(tool_results)} tool results back to Claude", file=sys.stderr)

                conversation.append({"role": "user", "content": tool_results})

                message = self.run_inference(conversation)
                conversation.append({"role": "assistant", "content": message.content})

                if self.verbose:
                    print(f"Received followup response with {len(message.content)} content blocks", file=sys.stderr)

        if self.verbose:
            print("Chat session ended", file=sys.stderr)

    def run_inference(self, conversation: list) -> anthropic.types.Message:
        tools = [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.input_schema,
            }
            for t in self.tools
        ]

        if self.verbose:
            print(f"Making API call to Claude with model: {MODEL} and {len(tools)} tools", file=sys.stderr)

        message = self.client.messages.create(
            model=MODEL,
            max_tokens=1024,
            messages=conversation,
            tools=tools,
        )

        if self.verbose:
            print("API call successful, response received", file=sys.stderr)

        return message


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verbose", action="store_true", help="enable verbose logging")
    args = parser.parse_args()

    client = anthropic.Anthropic()
    if args.verbose:
        print("Anthropic client initialized", file=sys.stderr)

    tools = [READ_FILE_DEFINITION, LIST_FILES_DEFINITION, BASH_DEFINITION, EDIT_FILE_DEFINITION]
    if args.verbose:
        print(f"Initialized {len(tools)} tools", file=sys.stderr)

    agent = Agent(client, tools=tools, verbose=args.verbose)
    agent.run()


if __name__ == "__main__":
    main()
