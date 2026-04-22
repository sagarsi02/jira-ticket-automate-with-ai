# Jira AI Assistant — Architecture & Flow

## Project Structure

```
jira-ticket-automate-tool/
│
├── main.py                      # Entry point — starts the CLI
│
├── config/
│   ├── __init__.py
│   └── settings.py              # Env vars, LLM (GPT-4o) initialization
│
├── core/
│   ├── __init__.py
│   └── jira_client.py           # Jira API client instance + JSON helper
│
├── tools/
│   ├── __init__.py              # Collects ALL_TOOLS list
│   ├── project_tools.py         # list_projects
│   ├── issue_tools.py           # search_issues, get_issue, create_issue, update_issue
│   ├── transition_tools.py      # get_transitions, transition_issue
│   ├── comment_tools.py         # get_comments, add_comment
│   ├── worklog_tools.py         # log_work, get_worklogs
│   └── activity_tools.py        # get_activity, assign_issue
│
├── agent/
│   ├── __init__.py
│   ├── prompt.py                # System prompt + ChatPromptTemplate
│   └── agent.py                 # Agent + executor + session memory + run()
│
├── ui/
│   ├── __init__.py
│   └── cli.py                   # Rich terminal UI, welcome screen, REPL loop
│
├── ARCHITECTURE.md              # This file
├── .env                         # Credentials (never commit)
├── pyproject.toml               # Dependencies
└── README.md
```

---

## Step-by-Step Application Flow

### Step 1 — Startup: `main.py`
```
python main.py
       │
       └──► ui.cli.main()
```
- The only job of `main.py` is to call `main()` from the UI layer.
- Keeps the entry point clean with zero business logic.

---

### Step 2 — Configuration: `config/settings.py`
```
settings.py
    │
    ├── load_dotenv()           ← reads .env file
    ├── JIRA_INSTANCE_URL       ← Jira cloud URL
    ├── JIRA_USERNAME           ← your email
    ├── JIRA_API_TOKEN          ← Jira API token
    └── llm = ChatOpenAI(...)   ← GPT-4o instance
```
- Loads all secrets from `.env` once at import time.
- The `llm` object is shared by the agent layer via import.

---

### Step 3 — Jira Client: `core/jira_client.py`
```
jira_client.py
    │
    ├── jira = Jira(url, username, password, cloud=True)
    └── _j(obj) → JSON string helper
```
- Single Jira client instance used by every tool.
- `_j()` serializes Jira API responses into readable JSON strings.

---

### Step 4 — Tools: `tools/`

Each file is a domain module containing LangChain `@tool` functions:

```
tools/
    ├── project_tools.py    →  list_projects()
    ├── issue_tools.py      →  search_issues(), get_issue(), create_issue(), update_issue()
    ├── transition_tools.py →  get_transitions(), transition_issue()
    ├── comment_tools.py    →  get_comments(), add_comment()
    ├── worklog_tools.py    →  log_work(), get_worklogs()
    └── activity_tools.py   →  get_activity(), assign_issue()
```

**How a tool works:**
```
User asks: "Create a bug in project ABC"
                │
                ▼
    Agent decides → call create_issue()
                │
                ▼
    create_issue() calls → jira.create_issue(fields)   ← Jira REST API
                │
                ▼
    Returns string: "Created ABC-42: Login button broken"
```

**Image Analysis — Automatic inside `get_issue`:**
```
User asks: "Analyze ticket DEV-42"
                │
                ▼
    Agent calls get_issue("DEV-42")
                │
                ▼
    get_issue fetches issue fields from Jira REST API
                │
                ▼
    Checks fields.attachment[] for image files
    (png, jpg, gif, webp, bmp)
                │
         ┌──────┴──────────────────────────────┐
    no images                            images found
         │                                     │
    skips analysis              for each image:
         │                      ├── download via authenticated GET
         │                      ├── base64 encode
         │                      └── send to GPT-4o vision with prompt:
         │                          "Analyze this image from {issue_key}..."
         │                                     │
         └──────────────┬──────────────────────┘
                        ▼
    Returns combined JSON:
    {
      "key": "DEV-42",
      "summary": "...",
      "description": "...",
      "attachments_total": 2,
      "image_analyses": [
        {
          "filename": "screenshot.png",
          "mimeType": "image/png",
          "analysis": "The image shows a login page with a red 500 error banner..."
        }
      ]
    }
                        │
                        ▼
    Agent MUST include image findings in its final answer
    (enforced by MANDATORY IMAGE RULE in system prompt)
```

`tools/__init__.py` exports `ALL_TOOLS` — the complete list consumed by the agent.

---

### Step 5 — Agent Layer: `agent/`

#### `agent/prompt.py`
```
SYSTEM prompt (instructions + tool list)
    +
ChatPromptTemplate:
    ├── system message    ← behavior rules
    ├── chat_history      ← conversation memory placeholder
    ├── human input       ← current user message
    └── agent_scratchpad  ← LangChain internal reasoning steps
```

#### `agent/agent.py`
```
create_tool_calling_agent(llm, ALL_TOOLS, prompt)
                │
                ▼
        AgentExecutor
    (runs agent + tools in a loop until answer is ready)
                │
                ▼
    InMemoryChatMessageHistory
    (stores all messages for the current session)
                │
                ▼
    RunnableWithMessageHistory
    (wraps executor + automatically injects chat_history)
                │
                ▼
        run(user_input) → str
    (public function called by the UI)
```

---

### Step 6 — UI Layer: `ui/cli.py`
```
main()
  │
  ├── _welcome()              ← prints banner + tool table (Rich)
  │
  └── while True:
        │
        ├── console.input()   ← reads user message
        │
        ├── run(user_input)   ← calls agent layer
        │
        └── console.print()   ← displays response in a Rich panel
```

---

## Full End-to-End Request Flow

```
User types: "Show me all open bugs in project DEV"
    │
    ▼
ui/cli.py  →  run(user_input)
    │
    ▼
agent/agent.py  →  RunnableWithMessageHistory.invoke()
    │              (injects chat history automatically)
    ▼
agent/prompt.py →  builds full prompt
    [system] + [history] + [user message] + [scratchpad]
    │
    ▼
GPT-4o (LLM)  →  decides to call search_issues()
    │              with JQL: "project = DEV AND issuetype = Bug AND status = Open"
    ▼
tools/issue_tools.py  →  search_issues(jql)
    │
    ▼
core/jira_client.py  →  jira.jql(...)  →  Jira Cloud REST API
    │
    ▼
Returns JSON list of issues
    │
    ▼
GPT-4o formats a human-readable response
    │
    ▼
ui/cli.py  →  prints response in a Rich green panel
```

---

## Layer Responsibilities Summary

| Layer | File(s) | Responsibility |
|---|---|---|
| **Entry** | `main.py` | Start the app |
| **Config** | `config/settings.py` | Secrets, LLM setup |
| **Core** | `core/jira_client.py` | Jira API connection |
| **Tools** | `tools/*.py` | Jira actions (the verbs) |
| **Agent** | `agent/prompt.py`, `agent/agent.py` | AI reasoning + memory |
| **UI** | `ui/cli.py` | User interaction |

---

## Environment Variables (`.env`)

```env
JIRA_INSTANCE_URL=https://your-org.atlassian.net
JIRA_USERNAME=you@example.com
JIRA_API_TOKEN=your_jira_api_token
OPENAI_API_KEY=your_openai_api_key
```

---

## Adding a New Tool (How to Extend)

1. Create or open the relevant file in `tools/`
2. Define a new `@tool` function
3. Add it to `ALL_TOOLS` in `tools/__init__.py`
4. Mention it in the `SYSTEM` prompt in `agent/prompt.py`

No changes needed to `agent/agent.py`, `ui/cli.py`, or `main.py`.
