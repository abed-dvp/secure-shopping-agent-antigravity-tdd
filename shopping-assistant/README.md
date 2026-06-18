# Secure Shopping Assistant AI Agent

This project was built as part of Kaggle's 5-Day AI Agents: Intensive Vibe Coding Course with Google, specifically the codelab "Vibecode and Secure an AI Agent Lifecycle with Antigravity and TDD".

*Note: Google Cloud and GitHub are not required by the original codelab; this repository is published for documentation and portfolio purposes.*

---

## Project Overview
This project is an AI-powered retail shopping assistant built using the Google ADK 2.0 framework. The assistant helps customers with shopping queries and includes a secure tool to redeem single-use discount codes (such as `WELCOME50` and `SUMMER20`) for registered users.

## What This Project Demonstrates
This project showcases the integration of agent development with strict **Test-Driven Development (TDD)** and **security gating** methodologies. We implement multiple layers of security to verify that tools behave exactly within their bounds, secrets are never hardcoded, and runtime executions are validated.

---

## Architecture & Project Structure

```
shopping-assistant/
├── .agents/                   # Customizations and security guidelines
│   ├── CONTEXT.md             # Local project context & secure coding standards
│   ├── AGENTS.md              # Project-scoped agent rules (TDD Planning Gate)
│   ├── hooks.json             # Runtime tool interception configuration
│   ├── scripts/               # Validation scripts executed by hooks
│   └── skills/                # Local custom agent skills (STRIDE Threat Modeling)
├── .semgrep/                  # Custom Semgrep configuration
│   └── rules.yaml             # Rule to detect hardcoded Google API keys
├── app/                       # Core agent and application source
│   ├── agent.py               # Main agent reasoning loop, models, and tools
│   └── agent_runtime_app.py   # FastAPI server wrapping the agent
├── tests/                     # Unit, integration, and security tests
│   ├── unit/                  # Unit tests (including tool validation)
│   └── test_agent.py          # Outcome-based security test suite
├── .pre-commit-config.yaml    # Git pre-commit hook pipeline configuration
├── threat_model.md            # STRIDE threat model output
└── pyproject.toml             # Python project definition & dependencies
```

---

## Key Security Concepts

This project implements the following security mechanisms:

1. **Local Project Context (`.agents/CONTEXT.md`)**: Configures the agent's environment with secure paved roads, tool input validations, shell execution bans, and pre-commit remediation loop guidelines.
2. **TDD Planning Gate (`.agents/AGENTS.md`)**: Ensures that all task planning phases decompose features into modular stages with a dedicated *Security Boundaries & Assertions* section.
3. **STRIDE Threat Modeling Skill (`.agents/skills/stride-threat-model`)**: A custom agent skill that analyzes boundaries, entry points, and storage layers to produce a comprehensive threat model document (`threat_model.md`).
4. **Semgrep Custom Rule (`.semgrep/rules.yaml`)**: Automatically scans for hardcoded Google API key prefixes (matching regex `AIzaSy[A-Za-z0-9_\-]*`) in Python files.
5. **Git Pre-Commit Security Gate (`.pre-commit-config.yaml`)**: Prevents commits with hardcoded secrets or poor formatting by running local hooks (`end-of-file-fixer`, `trailing-whitespace-trimmer`, and the local `Semgrep` scan).
6. **Antigravity PreToolUse Hook (`.agents/hooks.json`)**: Configures runtime interception of the `run_command` tool, passing invocation metadata to `.agents/scripts/validate_tool_call.py` to block destructive shell commands like `rm -rf /` before they execute.
7. **Pre-Commit Remediation Loop**: Demonstrates the workflow of receiving a security validation failure, applying targeted refactoring (moving hardcoded keys to environment variables), running tests, and successfully recommitting.

---

## Setup & Execution

### 1. Requirements
Ensure you have the following installed:
*   [uv](https://docs.astral.sh/uv/) (Astral's fast Python package manager)
*   [agents-cli](https://github.com/google-gemini/google-agents-cli) (`uv tool install google-agents-cli`)
*   [Git](https://git-scm.com/)

### 2. Install Dependencies
Sync project dependencies and setup your local virtual environment:
```bash
uv sync
```

### 3. Activating Pre-commit Hooks
Install the pre-configured Git hooks:
```bash
uv run pre-commit install
```

### 4. Setting the Gemini API Key
To load the API key securely, export it as an environment variable in your terminal:
*   **Linux/macOS**:
    ```bash
    export GEMINI_API_KEY="your-actual-api-key-here"
    ```
*   **Windows (PowerShell)**:
    ```powershell
    $env:GEMINI_API_KEY="your-actual-api-key-here"
    ```

### 5. Running Security Tests
Run the outcome-based security test suite to verify tool boundaries:
```bash
uv run pytest tests/test_agent.py
```

### 6. Running Semgrep Scans
Run the custom Semgrep rules scan manually:
```bash
uv run semgrep --error --config .semgrep/rules.yaml app/agent.py
```

### 7. Launching the Local ADK Playground
Start the local web UI for testing and interacting with your agent:
```bash
uv run adk web app --host 127.0.0.1 --port 8080
```
Open [http://127.0.0.1:8080](http://127.0.0.1:8080) or [http://127.0.0.1:8080/dev-ui/?app=app](http://127.0.0.1:8080/dev-ui/?app=app) in your web browser.
