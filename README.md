# Jira Ticket Automate Tool

A conversational AI assistant that lets you manage Jira entirely through natural language in your terminal. Powered by LangChain + GPT-4o (OpenAI) with a Rich terminal UI.

---

## What It Does

- Search, create, update, and transition Jira issues by typing plain English
- Read and post comments, log work hours, assign issues
- **AI Vision** — automatically analyzes image attachments on issues (screenshots, error logs, diagrams) using GPT-4o vision
- Maintains full conversation memory within each session

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.11 or higher |
| Jira Cloud account | with API token |
| OpenAI account | with API key (GPT-4o access) |

---

## Quick Start — Docker (no local Python needed)

The fastest way to run this tool is with Docker. You only need [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed.

### Step 1 — Clone the repo

```bash
git clone <repo-url>
cd jira-ticket-automate-tool
```

### Step 2 — Create your `.env` file

```bash
cp .env.example .env   # or create .env manually (see Configuration section below)
```

Fill in the four required values:

```env
OPENAI_API_KEY=sk-...
JIRA_INSTANCE_URL=https://your-org.atlassian.net
JIRA_USERNAME=you@yourcompany.com
JIRA_API_TOKEN=ATATT3xFf...
```

### Step 3 — Build the image

```bash
docker build -t jira-tool .
```

### Step 4 — Run

```bash
docker run -it --env-file .env jira-tool
```

The `-it` flags keep the interactive terminal alive so you can type commands. Press `Ctrl-C` or type `exit` to quit.

> **Tip:** Re-run Step 3 only when you change `pyproject.toml` or source files. After that, Step 4 is all you need each time.

---

## Installation (local Python alternative)

### Option A — uv (recommended, fast)

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repo
git clone <repo-url>
cd jira-ticket-automate-tool

# Create virtual environment and install dependencies
uv sync
```

### Option B — pip

```bash
git clone <repo-url>
cd jira-ticket-automate-tool

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -e .
```

---

## Configuration — `.env` File

Create a `.env` file in the project root (copy the block below) and fill in your credentials:

```env
# ── OpenAI ─────────────────────────────────────────────────────────────────
# Get from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-...your_openai_api_key...

# ── Jira ───────────────────────────────────────────────────────────────────
# Your Jira Cloud URL  (no trailing slash)
JIRA_INSTANCE_URL=https://your-org.atlassian.net

# The email you use to log in to Jira
JIRA_USERNAME=you@yourcompany.com

# Jira API token — generate at: https://id.atlassian.com/manage-profile/security/api-tokens
JIRA_API_TOKEN=ATATT3xFf...your_jira_api_token...
```

### How to get each value

| Variable | Where to find it |
|---|---|
| `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) → Create new secret key |
| `JIRA_INSTANCE_URL` | Your browser URL when on Jira — e.g. `https://acme.atlassian.net` |
| `JIRA_USERNAME` | The email address you log into Jira with |
| `JIRA_API_TOKEN` | [id.atlassian.com → Security → API tokens](https://id.atlassian.com/manage-profile/security/api-tokens) → Create API token |

> **Never commit `.env` to git.** It is already listed in `.gitignore`.

---

## Running the Tool

```bash
# With uv
uv run python main.py

# With pip / activated venv
python main.py
```

You will see a welcome banner listing all 13 available tools, then a prompt where you can type freely.

---

## Example Commands

```
You: Show me all open bugs in project DEV
You: Create a Story in GP with summary "Add dark mode toggle" and priority High
You: What is the status of DEV-42?
You: Analyze ticket DEV-99          ← will also describe any image attachments
You: Transition DEV-42 to In Progress
You: Log 2h on DEV-42
You: Add comment to DEV-42: Ready for review
You: Assign DEV-42 to alice@company.com
You: Show me all issues assigned to me in the current sprint
```

Type `exit` or press `Ctrl-C` to quit.

---

## Switching LLMs — Using Anthropic Claude Instead of OpenAI

The LLM is isolated to two files. Switching to Claude (or any other LangChain-supported model) requires changes only in those two places.

### Step 1 — Add the Anthropic package

**pyproject.toml** — replace `langchain-openai` with `langchain-anthropic`:

```toml
dependencies = [
    "atlassian-python-api>=4.0.7",
    "langchain>=0.1.0,<0.3.0",
-   "langchain-openai>=0.1.0",
-   "openai>=1.10.0",
+   "langchain-anthropic>=0.1.0",
    "python-dotenv>=1.2.2",
    "rich>=15.0.0",
]
```

Then reinstall:

```bash
uv sync        # or: pip install langchain-anthropic
```

### Step 2 — Update `.env`

Remove `OPENAI_API_KEY` and add your Anthropic key:

```env
# Get from: https://console.anthropic.com/settings/keys
ANTHROPIC_API_KEY=sk-ant-...your_anthropic_api_key...

JIRA_INSTANCE_URL=https://your-org.atlassian.net
JIRA_USERNAME=you@yourcompany.com
JIRA_API_TOKEN=ATATT3xFf...your_jira_api_token...
```

### Step 3 — Update `config/settings.py`

```python
# Before (OpenAI)
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o", temperature=0)

# After (Anthropic)
from langchain_anthropic import ChatAnthropic
llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)
```

Available Anthropic model IDs:

| Model | ID | Best for |
|---|---|---|
| Claude Sonnet 4.6 | `claude-sonnet-4-6` | Best balance of speed and capability |
| Claude Opus 4.7 | `claude-opus-4-7` | Highest capability, slower |
| Claude Haiku 4.5 | `claude-haiku-4-5-20251001` | Fastest, lowest cost |

### Step 4 — Update image analysis in `tools/issue_tools.py`

The current image analysis uses OpenAI's `image_url` format. Claude uses a different message format. Replace the `HumanMessage` construction inside `_analyze_images()`:

```python
# Before (OpenAI format)
msg = HumanMessage(content=[
    {"type": "text", "text": f"...{issue_key}..."},
    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
])

# After (Anthropic format)
msg = HumanMessage(content=[
    {"type": "text", "text": f"...{issue_key}..."},
    {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": mime,        # e.g. "image/png"
            "data": b64,
        },
    },
])
```

> **No other files need changing.** `agent/agent.py`, `agent/prompt.py`, `ui/cli.py`, and all other tool files are LLM-agnostic.

---

## Architecture

For the complete end-to-end flow — layer responsibilities, data flow diagrams, image analysis pipeline, and how to add new tools — see:

**[ARCHITECTURE.md](./ARCHITECTURE.md)**

Quick summary of layers:

```
User input
    │
    ▼
ui/cli.py           ← Rich REPL, reads input, displays response
    │
    ▼
agent/agent.py      ← LangChain AgentExecutor + session memory
    │
    ▼
config/settings.py  ← LLM instance (GPT-4o or Claude)
    │
    ▼
tools/*.py          ← 13 @tool functions (search, create, comment, etc.)
    │
    ▼
core/jira_client.py ← shared Jira singleton
    │
    ▼
Jira Cloud REST API + OpenAI/Anthropic API
```

---

## Project Structure

```
jira-ticket-automate-tool/
├── main.py                  # Entry point
├── .env                     # Your credentials (never commit)
├── pyproject.toml           # Dependencies
├── config/
│   └── settings.py          # LLM setup + env vars  ← change LLM here
├── core/
│   └── jira_client.py       # Jira client singleton
├── tools/
│   ├── __init__.py          # ALL_TOOLS export
│   ├── issue_tools.py       # search, get, create, update + vision  ← change image format here
│   ├── project_tools.py
│   ├── transition_tools.py
│   ├── comment_tools.py
│   ├── worklog_tools.py
│   └── activity_tools.py
├── agent/
│   ├── prompt.py            # System prompt + ChatPromptTemplate
│   └── agent.py             # AgentExecutor + history + run()
└── ui/
    └── cli.py               # Rich terminal UI
```
