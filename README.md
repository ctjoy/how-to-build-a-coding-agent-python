# 🧠 Build Your Own Coding Agent via a Step-by-Step Workshop

> This is a fork of [ghuntley/how-to-build-a-coding-agent](https://github.com/ghuntley/how-to-build-a-coding-agent), adapted to Python.

Welcome! 👋 This workshop will guide you through building your own **AI-powered coding assistant** — starting from a basic chatbot, and adding powerful tools like file reading, shell command execution, and code searching.

You don't need to be an AI expert. Just follow along and build step-by-step!

🌐 **Want a detailed overview?** Check out the blog post: [ghuntley.com/agent](https://ghuntley.com/agent/)

---

## 🎯 What You'll Learn

By the end of this workshop, you'll understand how to:

- ✅ Connect to the Anthropic Claude API
- ✅ Build a simple AI chatbot
- ✅ Add tools like reading files, editing code, and running commands
- ✅ Handle tool requests and errors
- ✅ Build an agent that gets smarter with each step

---

## 🛠️ What We're Building

You'll build 6 versions of a coding assistant. 

Each version adds more features:

1. **Basic Chat** — talk to Claude
2. **File Reader** — read code files
3. **File Explorer** — list files in folders
4. **Command Runner** — run shell commands
5. **File Editor** — modify files
6. **Code Search** — search your codebase with patterns

```mermaid
graph LR
    subgraph "Application Progression"
        A[chat.py<br/>Basic Chat] --> B[read.py<br/>+ File Reading]
        B --> C[list_files.py<br/>+ Directory Listing]
        C --> D[bash_tool.py<br/>+ Shell Commands]
        D --> E[edit_tool.py<br/>+ File Editing]
        E --> F[code_search_tool.py<br/>+ Code Search]
    end
    
    subgraph "Tool Capabilities"
        G[No Tools] --> H[read_file]
        H --> I[read_file<br/>list_files]
        I --> J[read_file<br/>list_files<br/>bash]
        J --> K[read_file<br/>list_files<br/>bash<br/>edit_file]
        K --> L[read_file<br/>list_files<br/>bash<br/>code_search]
    end
    
    A -.-> G
    B -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
```

At the end, you'll end up with a powerful local developer assistant!



---

## 🧱 How It Works (Architecture)

Each agent works like this:

1. Waits for your input
2. Sends it to Claude
3. Claude may respond directly or ask to use a tool
4. The agent runs the tool (e.g., read a file)
5. Sends the result back to Claude
6. Claude gives you the final answer

We call this the **event loop** — it's like the agent's heartbeat.

```mermaid
graph TB
    subgraph "Agent Architecture"
        A[Agent] --> B[Anthropic Client]
        A --> C[Tool Registry]
        A --> D[getUserMessage Function]
        A --> E[Verbose Logging]
    end
    
    subgraph "Shared Event Loop"
        F[Start Chat Session] --> G[Get User Input]
        G --> H{Empty Input?}
        H -->|Yes| G
        H -->|No| I[Add to Conversation]
        I --> J[run_inference]
        J --> K[Claude Response]
        K --> L{Tool Use?}
        L -->|No| M[Display Text]
        L -->|Yes| N[Execute Tools]
        N --> O[Collect Results]
        O --> P[Send Results to Claude]
        P --> J
        M --> G
    end
    
    subgraph "Tool Execution Loop"
        N --> Q[Find Tool by Name]
        Q --> R[Execute Tool Function]
        R --> S[Capture Result/Error]
        S --> T[Add to Tool Results]
        T --> U{More Tools?}
        U -->|Yes| Q
        U -->|No| O
    end
```

## 🚀 Getting Started

### ✅ Prerequisites

* Python 3.10+
* An [Anthropic API Key](https://www.anthropic.com/product/claude)

### 🔧 Set Up Your Environment

```bash
pip install -r requirements.txt
```

### 🔐 Add Your API Key

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

---

## 🏁 Start with the Basics

### 1. `chat.py` — Basic Chat

A simple chatbot that talks to Claude.

```bash
python chat.py
```

* ➡️ Try: "Hello!"
* ➡️ Add `--verbose` to see detailed logs

---

## 🛠️ Add Tools (One Step at a Time)

### 2. `read.py` — Read Files

Now Claude can read files from your computer.

```bash
python read.py
```

* ➡️ Try: "Read fizzbuzz.js"

---

### 3. `list_files.py` — Explore Folders

Lets Claude look around your directory.

```bash
python list_files.py
```

* ➡️ Try: "List all files in this folder"
* ➡️ Try: "What's in fizzbuzz.js?"

---

### 4. `bash_tool.py` — Run Shell Commands

Allows Claude to run safe terminal commands.

```bash
python bash_tool.py
```

* ➡️ Try: "Run git status"
* ➡️ Try: "List all .py files using bash"

---

### 5. `edit_tool.py` — Edit Files

Claude can now **modify code**, create files, and make changes.

```bash
python edit_tool.py
```

* ➡️ Try: "Create a Python hello world script"
* ➡️ Try: "Add a comment to the top of fizzbuzz.js"

---

### 6. `code_search_tool.py` — Search Code

Use pattern search (powered by [ripgrep](https://github.com/BurntSushi/ripgrep)).

```bash
python code_search_tool.py
```

* ➡️ Try: "Find all function definitions in Python files"
* ➡️ Try: "Search for TODO comments"

---

## 🧪 Sample Files (Already Included)

1. `fizzbuzz.js`: for file reading and editing
1. `riddle.txt`: a fun text file to explore
1. `AGENT.md`: info about the project environment

---

## 🐞 Troubleshooting

**API key not working?**

* Make sure it's exported: `echo $ANTHROPIC_API_KEY`
* Check your quota on [Anthropic's dashboard](https://www.anthropic.com)

**Python errors?**

* Run `pip install -r requirements.txt`
* Make sure you're using Python 3.10 or later

**Tool errors?**

* Use `--verbose` for full error logs
* Check file paths and permissions

---

## 💡 How Tools Work (Under the Hood)

Tools are like plugins. You define:

* **Name** (e.g., `read_file`)
* **Input Schema** (what info it needs)
* **Function** (what it does)

Example tool definition in Python:

```python
READ_FILE_DEFINITION = ToolDefinition(
    name="read_file",
    description="Read the contents of a given relative file path.",
    input_schema={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "The relative path of a file."}
        },
        "required": ["path"],
    },
    function=read_file,
)
```

Schema definitions use plain Python dicts — simple and easy to read.

---

## 🧭 Workshop Path: Learn by Building

| Phase | What to Focus On                                    |
| ----- | --------------------------------------------------- |
| **1** | `chat.py`: API integration and response handling    |
| **2** | `read.py`: Tool system, schema definition           |
| **3** | `list_files.py`: Multiple tools, file system        |
| **4** | `bash_tool.py`: Shell execution, error capture      |
| **5** | `edit_tool.py`: File editing, safety checks         |
| **6** | `code_search_tool.py`: Pattern search, ripgrep      |

---

## 🚀 What's Next?

Once you complete the workshop, try building:

* Custom tools (e.g., API caller, web scraper)
* Tool chains (run tools in a sequence)
* Memory features (remember things across sessions)
* A web UI for your agent
* Integration with other AI models

---

## 📦 Summary

This workshop helps you:

* Understand agent architecture
* Learn to build smart assistants
* Grow capabilities step-by-step
* Practice using Claude and Python together

---

Have fun exploring and building your own AI-powered tools! 💻✨

If you have questions or ideas, feel free to fork the repo, open issues, or connect with the community!
