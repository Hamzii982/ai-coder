# AI Engineer - Autonomous CLI Coding Agent

An **AI-powered software engineer** that runs in your terminal. It understands your codebase, reads and modifies files, executes commands, and works with you through a safety-gated approval flow powered by LangGraph.

Built on top of **LangGraph**, **GPT-4o-mini**, and **Rich** for a polished terminal experience.

---

## Features

- **Autonomous code understanding** — automatically maps your repository structure and reads relevant files before making changes
- **6-phase execution workflow** — Understand → Explore → Plan → Implement → Verify → Report
- **Human-in-the-loop safety gate** — dangerous operations (write, execute, delete) require your approval; safe operations (read, list, search) are auto-approved
- **Live streaming output** — watch the agent's reasoning tokens stream in real time
- **Diff preview** — see a git-style unified diff before any file modification is applied
- **Persistent project context** — `engineer_info.md` auto-generated to remember project conventions across sessions
- **11 built-in tools** — read/search/modify/create files, execute bash, find files, and more
- **Session commands** — `/help`, `/clear`, `/history`, `/context`, `/exit`

---

## Installation

### Prerequisites

- Python **3.10+**
- An **OpenAI API key** (`OPENAI_API_KEY` environment variable)

### Install via pip

```bash
pip install --upgrade ai-engineer
```

### Install from source

```bash
# Clone the repository
git clone git@github.com:Hamzii982/ai-coder.git
cd ai-coder

# Install in editable mode
pip install -e .
```

### Set your API key

```bash
# Linux / macOS
export OPENAI_API_KEY="sk-..."

# Windows (Command Prompt)
set OPENAI_API_KEY="sk-..."

# Windows (PowerShell)
$env:OPENAI_API_KEY="sk-..."

# Or create a .env file in the project root
echo "OPENAI_API_KEY=sk-..." > .env
```

---

## Usage

### Start a session

```bash
engineer
```

Or if running from source:

```bash
python main.py
```

### Interactive Workflow

```
┌─────────────────────────────────────────────────────┐
│             AI Agent CLI                            │
├─────────────────────────────────────────────────────┤
│                                                     │
│ You: Add input validation to the login endpoint      │
│                                                     │
│ Assistant: I'll start by exploring the codebase     │
│ to understand the current authentication setup...    │
│                                                     │
│   ✓ Calling tool: read_file                          │
│   ✓ Calling tool: search_codebase                    │
│                                                     │
│ ┌────── Plan ──────────────────────────────────┐   │
│ │ 1. Inspect auth routes                        │   │
│ │ 2. Add validation middleware                  │   │
│ │ 3. Update the login handler                   │   │
│ │ 4. Run tests                                  │   │
│ └───────────────────────────────────────────────┘   │
│                                                     │
│ ┌──── Tool Request ─────────────────┐               │
│ │ Tool: edit_file_lines             │               │
│ │ File: src/routes/auth.py          │               │
│ │ Lines: 14-22                      │               │
│ └────────────────────────────────────┘               │
│                                                     │
│ Proposed Changes for: src/routes/auth.py             │
│ ─────────────────────────────────────                │
│ --- a/src/routes/auth.py                             │
│ +++ b/src/routes/auth.py                             │
│ @@ -14,9 +14,12 @@                                   │
│  def login(request):                                  │
│ +    if not request.email:                            │
│ +        return BadRequest("Email required")          │
│      ...                                              │
│ ─────────────────────────────────────                │
│                                                     │
│ Approve this tool call? [Y/n]:                       │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Commands

| Command | Description |
|---------|-------------|
| `/help` | Show available commands |
| `/clear` | Reset conversation history (keeps system prompt) |
| `/history` | Display the current conversation |
| `/context` | Show thread message count and system prompt |
| `/exit`, `/quit`, `/q` | End the session |

---

## Safety Model

The agent classifies tools into two tiers:

| Tier | Tools | Requires Approval |
|------|-------|:-----------------:|
| Safe | `read_file`, `list_files`, `search` | ❌ Auto-approved |
| Dangerous | `edit_file_lines`, `replace_str`, `create_file`, `create_directory`, `execute_bash`, `find_files`, `read_multiple_files`, `search_codebase` | ✅ Yes |

For dangerous tools that modify code, a **git-style diff preview** is shown before asking for approval, so you can see exactly what will change.

---

## Project Structure

```
ai-coder/
├── main.py                       # CLI entry point
├── setup.py                      # Package configuration
├── requirements.txt              # Dependencies
├── src/
│   ├── agent.py                  # LangGraph state machine definition
│   ├── nodes/
│   │   ├── human_gate.py         # Approval gate (interrupt-based)
│   │   ├── llm_call.py           # LLM invocation + message trimming
│   │   └── tool_execution.py     # (reserved)
│   ├── tools/
│   │   ├── bash.py               # execute_bash
│   │   ├── create_directory.py   # create_directory
│   │   ├── create_file.py        # create_file
│   │   ├── edit_file_lines.py    # edit_file_lines (preferred editor)
│   │   ├── find_files.py         # find_files (glob matching)
│   │   ├── list_files.py         # list_files (recursive)
│   │   ├── modify_file_block.py  # modify_file_block (fallback)
│   │   ├── read_file.py          # read_file (line-numbered)
│   │   ├── read_multiple_files.py# read_multiple_files
│   │   ├── replace_str.py        # replace_str (surgical)
│   │   ├── search.py             # grep_search
│   │   ├── search_codebase.py    # search_codebase (context-aware)
│   │   └── tool_list.py          # Tool registry
│   ├── prompts/
│   │   └── software_engineer.md  # 467-line system prompt
│   ├── ui/
│   │   ├── cli.py                # CLIUI + AgentPrinter (Rich)
│   │   ├── diff.py               # Git-style diff renderer
│   │   └── terminal.py           # Status panel (Live)
│   └── utils/
│       ├── handle_command.py     # Slash command parser
│       ├── indexer.py            # Repository map generator
│       └── info_manager.py       # engineer_info.md manager
```

---

## Configuration

### engineer_info.md

When you ask the agent to modify code or it discovers important project characteristics, it will auto-create an `engineer_info.md` file in your project root. This file acts as **long-term project memory** — conventions, tech stack, test frameworks, build steps — and is injected into every subsequent prompt.

You can also create this file manually:

```markdown
# Project Guidelines

- Framework: FastAPI
- Testing: pytest with httpx
- Code style: Black + isort
- Database: PostgreSQL via SQLAlchemy
```

---

## Development

```bash
# Install dev dependencies
pip install -e .

# Run the agent
python main.py
```

---

## Limitations

- **OpenAI-only** — currently locked to `gpt-4o-mini`. No Anthropic / local model support yet.
- **No test suite** — the project itself has no automated tests.
- **In-memory sessions** — conversation history is lost when the process exits.
- **No sandboxing** — `execute_bash` runs with your user's full permissions.
- **Single-threaded** — one session at a time.

---

## License

MIT