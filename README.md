# 🌸 Shirley: The Liferay Demo Specialist

**Shirley** is a specialized AI agent designed for **Liferay Solutions Engineers**. She is an expert architect capable of autonomously building high-impact Liferay demos using Fragments, Client Extensions, Objects, and Commerce APIs.

Running on **Antigravity**, **Gemini CLI**, **Claude Code**, **GitHub Copilot (CLI & VS Code)**, or **OpenAI Codex (CLI & IDE)**, with a custom **domain-based skill architecture**, Shirley understands the nuances of Liferay DXP development—from core CSS tokens to complex Headless API orchestrations.

---

## 🚀 Quick Start

### 1. Install Gemini CLI
Shirley runs on the [Gemini CLI](https://github.com/google/gemini-cli). To install the engine, run:

```bash
npm install -g @google/gemini-cli
```

### 2. "Hire" Shirley (Installation)
To give the Gemini CLI "Shirley's expertise," copy the `.gemini` folder from this repository into the root of your Liferay Workspace and also the `WHO_YOU_ARE.md` file: 

```bash
# In your workspace root
cp -r path/to/this/repo/.gemini .
cp path/to/this/repo/WHO_YOU_ARE.md .
```

> Using **Antigravity**, **Claude Code**, **GitHub Copilot**, or **OpenAI Codex** instead? See [Using Shirley with Antigravity](#-using-shirley-with-antigravity), [Using Shirley with GitHub Copilot](#-using-shirley-with-github-copilot-cli--vs-code), [Using Shirley with OpenAI Codex](#-using-shirley-with-openai-codex-cli--ide), or [Using Shirley with Claude Code](#-using-shirley-with-claude-code).

---

## 🧠 The Skill Architecture
Shirley's brain is split into specialized domains to keep context lean and accuracy high. Each domain has its own documentation and reference guides (the same skills exist under `.claude/skills/` for Claude Code):

*   **[Liferay UI Fragments](./.gemini/skills/liferay-ui-fragments/SKILL.md)**: Master of the DOM. Handles HTML, CSS tokens, and `LFR` editable tags.
*   **[Liferay CX Frontend](./.gemini/skills/liferay-cx-frontend/SKILL.md)**: Expert in packaging. Handles React Custom Elements and Client Extension integration.
*   **[Liferay Data APIs](./.gemini/skills/liferay-data-apis/SKILL.md)**: The data engine. Handles Objects, Headless APIs, and Commerce logic.
*   **[Liferay Server CX](./.gemini/skills/liferay-server-cx/SKILL.md)**: The backend logic. Specialized in Python/Node microservices and Object Actions.
*   **[Liferay MCP](./.gemini/skills/liferay-mcp/SKILL.md)**: The live connection. Discovers and calls Liferay APIs directly through the `liferay-mcp` server.
*   **[Liferay Admin](./.gemini/skills/liferay-admin/SKILL.md)**: The orchestrator. Handles workspace setup, deployment, Liferay Cloud, environments, feature flags, and performance.
*   **[Liferay AI Hub](./.gemini/skills/liferay-ai-hub/SKILL.md)**: AI Hub, AI Assistants, and chatbot Client Extensions.
*   **[Liferay Mobile App](./.gemini/skills/liferay-mobile-app/SKILL.md)**: React Native / Expo apps connected to Liferay.
*   **[PaaS Database Proxy Object with Reporting](./.gemini/skills/manage-paas-database-osgi-proxy-object-with-reporting/SKILL.md)**: Reporting dashboards over an external PostgreSQL database, via an OSGi Cognitive Gateway proxy object and cooperating table, chart, filter, search and export fragments.

Supporting skills:

*   **[Figma to Liferay Fragment](./.gemini/skills/figma-to-liferay-fragment/SKILL.md)**: Turns Figma designs or screenshots into fragments.
*   **[Generate Images](./.gemini/skills/generate-images/SKILL.md)**: Creates demo imagery (see below).
*   **[Generate Demo Video](./.gemini/skills/generate-demo-video/SKILL.md)**: Records scripted, narrated MP4 demo walkthroughs using Playwright + Gemini/OpenAI TTS + `ffmpeg`.
*   **[Playwright Scraper](./.gemini/skills/playwright-scraper/SKILL.md)**: Captures the fully rendered HTML of JavaScript-heavy sites.
*   **[Liferay Demo Site Initializer](./.gemini/skills/liferay-demo-site-initializer/SKILL.md)**: Opt-in only. Packages a complete, repeatable demo site. Used only when you explicitly ask for it.

---

## ⚙️ Configuration (`settings.json`)

To enable Shirley's full capabilities, you should configure your `settings.json`. Based on our current setup, your configuration should look like this:

```json
{
  "context": {
    "fileName": [
      "WHO_YOU_ARE.md"
    ]
  },
  "experimental": { 
    "enableAgents": true 
  },
  "agents": {
    "overrides": {
      "browser_agent": {
        "enabled": true
      }
    },
    "browser": {
      "sessionMode": "persistent",
      "visualModel": "gemini-2.5-computer-use-preview-10-2025"
    }
  },
  "mcpServers": {
    "liferay-mcp": {
      "httpUrl": "$LIFERAY_MCP_URL",
      "headers": {
        "Authorization": "Basic $LIFERAY_MCP_BASIC_AUTH"
      }
    }
  }
}
```

### Key Configuration Tips:
- **`context`**: Ensure `WHO_YOU_ARE.md` is included so Shirley always remembers her persona and protocols.
- **`experimental`**: Must be `true` to allow Shirley to use sub-agents for complex tasks.
- **`browser`**: Setting `sessionMode` to `persistent` allows Shirley to stay logged into your Liferay instance across different tasks.
- **`mcpServers`**: Registers the `liferay-mcp` server. Ensure that your system environment has the following variables configured (typically in a `.env` file or global system environment):
  - `LIFERAY_MCP_URL`: Point to your Liferay MCP servlet path (e.g., `https://<your-domain>/o/mcp`).
  - `LIFERAY_MCP_BASIC_AUTH`: Your Base64-encoded `username:password` string for authentication.

---

## 🚀 Using Shirley with Antigravity

Shirley runs natively in **Google Antigravity** (Antigravity CLI `agy`, Antigravity IDE, and Antigravity 2.0) using the `.agents/` customization directory and root `AGENTS.md`.

### 1. Copy the Antigravity files into your workspace

Copy `.agents/` and `AGENTS.md` into the root of your Liferay Workspace:

```bash
# In your workspace root
cp -r path/to/this/repo/.agents .
cp path/to/this/repo/AGENTS.md .
```

| Gemini CLI | Antigravity equivalent | What it does |
| :--- | :--- | :--- |
| `.gemini/skills/` | `.agents/skills/` | Auto-discovered skills and reference guides |
| `WHO_YOU_ARE.md` (via `context.fileName`) | `AGENTS.md` (workspace root) | Shirley's persona and Strict Execution Protocol, loaded automatically |
| `mcpServers` in `.gemini/settings.json` | `.agents/plugins/liferay-mcp/mcp_config.json` (or `~/.gemini/config/mcp_config.json`) | Registers the `liferay-mcp` Streamable HTTP server |
| `.gemini/ef-header/` | `.agents/ef-header/` | Example header fragment to reuse |

### 2. Configure environment variables & MCP

Set `LIFERAY_MCP_URL` (e.g., `https://<your-domain>/o/mcp`), `LIFERAY_MCP_BASIC_AUTH` (Base64 `username:password`), `GEMINI_API_KEY` (for `generate-images`), and `FIGMA_TOKEN` (for `figma-to-liferay-fragment`) in your environment. You can also place the `liferay-mcp` server definition in `~/.gemini/config/mcp_config.json` if you want it available globally across all workspaces.

---

## ✈️ Using Shirley with GitHub Copilot (CLI & VS Code)

Shirley works natively with **GitHub Copilot CLI** (`copilot`) and **VS Code GitHub Copilot (Agent Mode)** via the open `AGENTS.md` and `SKILL.md` standards — reusing the exact same `.agents/skills/` and `AGENTS.md` files as Antigravity.

### 1. Copy the Copilot & Agent files into your workspace

```bash
# In your workspace root
cp -r path/to/this/repo/.agents .
cp path/to/this/repo/AGENTS.md .
cp -r path/to/this/repo/.copilot .
cp -r path/to/this/repo/.vscode .
```

| File | Used by | What it does |
| :--- | :--- | :--- |
| `AGENTS.md` | Copilot CLI & VS Code Copilot | Shirley's persona, preferences, and Liferay execution rules |
| `.agents/skills/` | Copilot CLI & VS Code Copilot | Auto-discovered `SKILL.md` skills and reference guides |
| `.copilot/mcp-config.json` | GitHub Copilot CLI | Registers `liferay-mcp` (copy to `~/.copilot/mcp-config.json` for global CLI use) |
| `.vscode/mcp.json` | VS Code GitHub Copilot | Registers `liferay-mcp` automatically for the workspace |

### 2. Set your environment variables

Set `LIFERAY_MCP_URL`, `LIFERAY_MCP_BASIC_AUTH`, `GEMINI_API_KEY` (for `generate-images`), and `FIGMA_TOKEN` (for `figma-to-liferay-fragment`) as system environment variables, just like in the Claude Code setup above.

---

## ⚡ Using Shirley with OpenAI Codex (CLI & IDE)

Shirley works natively with **OpenAI Codex** (`codex` CLI and Codex IDE) via the open `AGENTS.md` and `SKILL.md` standards — reusing the exact same `.agents/skills/` and `AGENTS.md` files as Antigravity and GitHub Copilot.

### 1. Copy the Codex & Agent files into your workspace

```bash
# In your workspace root
cp -r path/to/this/repo/.agents .
cp path/to/this/repo/AGENTS.md .
cp -r path/to/this/repo/.codex .
```

| File | What it does |
| :--- | :--- |
| `AGENTS.md` | Shirley's persona, preferences, and Liferay execution rules (loaded automatically by Codex) |
| `.agents/skills/` | Auto-discovered `SKILL.md` skills and reference guides |
| `.codex/config.toml` | Configures workspace network access, `liferay-mcp` (Streamable HTTP), and optional Playwright MCP |

### 2. Configure MCP & environment variables

1. Update `url` in `.codex/config.toml` to your Liferay MCP endpoint (e.g., `https://<your-domain>/o/mcp`), or override it at launch:
   ```bash
   codex -c 'mcp_servers.liferay-mcp.url="https://<your-domain>/o/mcp"'
   ```
2. Export `LIFERAY_MCP_AUTH_HEADER` with the full Basic auth header value (Codex's `env_http_headers` sends the variable's value verbatim):
   ```bash
   export LIFERAY_MCP_AUTH_HEADER="Basic <base64(username:password)>"
   ```
3. For the `generate-images` skill, set either `GEMINI_API_KEY` (primary, `gemini-3.1-flash-image`) or `OPENAI_API_KEY` (automatic fallback using `gpt-image-1`). Set `FIGMA_TOKEN` if using `figma-to-liferay-fragment`.

### 3. Optional: Browser automation & Sandbox notes

- **Browser automation:** Codex CLI has no built-in browser subagent. Uncomment the `[mcp_servers.playwright]` block in `.codex/config.toml` (or use the `playwright-scraper` skill) so Shirley can inspect live retail sites and import fragments/Style Books in Liferay's UI.
- **Local CLI vs. Codex Cloud:** `.codex/config.toml` enables `network_access = true` under `[sandbox_workspace_write]` so local Codex CLI can talk to Liferay Cloud and external APIs. In **Codex Cloud** containers, network access is typically limited to the setup script — use local Codex CLI for live Liferay API/browser tasks.

---

## 🤖 Using Shirley with Claude Code

Shirley also runs on [Claude Code](https://docs.claude.com/en/docs/claude-code/overview). The repo carries a parallel setup for it, so you can use whichever CLI you prefer in the same workspace. The Gemini files are untouched and keep working.

### 1. Install Claude Code

```bash
npm install -g @anthropic-ai/claude-code
```

Then run `claude` once and sign in.

### 2. Copy the Claude files into your workspace

Copy these into the root of your Liferay Workspace (alongside, or instead of, the Gemini files):

```bash
# In your workspace root
cp -r path/to/this/repo/.claude .
cp path/to/this/repo/.mcp.json .
```

| Gemini CLI | Claude Code equivalent | What it does |
| :--- | :--- | :--- |
| `.gemini/skills/` | `.claude/skills/` | The same skills and reference guides |
| `WHO_YOU_ARE.md` (via `context.fileName`) | `.claude/CLAUDE.md` | Shirley's persona and Strict Execution Protocol, loaded automatically |
| `mcpServers` in `.gemini/settings.json` | `.mcp.json` (workspace root) | Registers the `liferay-mcp` server |
| — | `.claude/settings.json` | Pre-approves the `liferay-mcp` server so you aren't prompted |
| `.gemini/ef-header/` | `.claude/ef-header/` | Example header fragment to reuse |

> `.mcp.json` must sit in the workspace root, not inside `.claude/`. Claude Code only reads MCP servers from there.

### 3. Set your environment variables

**Claude Code does not read `.env` files.** Every variable must be a real system environment variable. Restart your terminal after setting them.

| Variable | Needed for |
| :--- | :--- |
| `LIFERAY_MCP_URL` | `liferay-mcp` server (e.g., `https://<your-domain>/o/mcp`) |
| `LIFERAY_MCP_BASIC_AUTH` | `liferay-mcp` server (Base64 `username:password`) |
| `GEMINI_API_KEY` | `generate-images` skill. Image generation still uses Google's API, because Claude cannot create images itself. |
| `FIGMA_TOKEN` | `figma-to-liferay-fragment` skill (see its [README](./.claude/skills/figma-to-liferay-fragment/README.md)) |

Windows (PowerShell):
```powershell
[System.Environment]::SetEnvironmentVariable('LIFERAY_MCP_URL', 'https://<your-domain>/o/mcp', 'User')
```

macOS / Linux: add `export LIFERAY_MCP_URL="https://<your-domain>/o/mcp"` (and the others) to `~/.zshrc` or `~/.bashrc`.

### 4. Check the other tools the skills call

The skills run these through the shell, the same as under Gemini:
- **Node.js** for the Figma fetch script.
- **Python 3** with `requests` for image generation and the API scripts, and `Pillow` for image cropping.
- **Playwright** (`pip install playwright` then `playwright install`) for the `playwright-scraper` skill.
- **Blade CLI** and the **`lcp` CLI** for deployments.

### 5. Start Claude Code and verify

```bash
cd <your-workspace>
claude
```

- Run `/mcp` and check that `liferay-mcp` shows as connected.
- Type `/` to see Shirley's skills. You can run one directly (e.g., `/liferay-ui-fragments`) or just describe the task and Shirley picks the right skill.

### What works differently in Claude Code

- **No built-in browser agent.** Gemini's `browser_agent` (persistent session, computer-use model) has no direct equivalent. Use the **Claude in Chrome** extension (`/chrome`), which drives your real Chrome so you stay logged into Liferay, or the `playwright-scraper` skill for capturing rendered pages.
- **No `--image` flag.** Put the image path in your prompt (e.g., `claude "Build a fragment from ./mockup.png"`), or paste or drag the image into the session.
- **Model and checkpointing settings don't carry over.** Use `/model` to pick a model. Claude Code's rewind is always available.
- **Sub-agents are built in.** No `enableAgents` setting is needed.

### Keeping both setups in sync

`.claude/` is the source of truth. Edit only `.claude/skills/`, `.claude/ef-header/` and `.claude/CLAUDE.md`, then rebuild the Gemini and Antigravity copies:

```bash
python sync-skills.py          # rewrites .gemini/skills, .agents/skills, WHO_YOU_ARE.md and AGENTS.md
python sync-skills.py --check  # reports drift without changing anything
```

The script swaps the `.claude/` paths and tool-specific references for each harness. It leaves alone the per-tool files: the Figma skill's `README.md`, `.gemini/settings.json`, `.agents/plugins/` and `.codex/config.toml`.

---

## 🎨 Image Generation Skill

Shirley uses the [generate-images](./.gemini/skills/generate-images/SKILL.md) skill to create professional-grade assets (Hero backgrounds, product thumbnails, avatars) so your demos never look like "empty templates."

### How the Key Works:
1.  **Primary (Google Gemini):** Store a Google API key with access to **Gemini Flash 3.1** as `GEMINI_API_KEY` in your system environment variables.
2.  **Fallback (OpenAI — ideal for Codex):** If `GEMINI_API_KEY` is not set and `OPENAI_API_KEY` is present, Shirley falls back to OpenAI's **`gpt-image-1`** endpoint (see [OPENAI_IMAGE_GUIDE.md](./.agents/skills/generate-images/references/OPENAI_IMAGE_GUIDE.md)).
3.  **Automatic Detection**: Shirley's Python templates pick up the key from your environment automatically without hardcoding secrets.

---

## 🛠️ Usage Protocol

Shirley follows a **Strict Execution Protocol**. When you ask her to build something, she will:
1.  **Research**: Activate the relevant domain skill (e.g., `liferay-ui-fragments`).
2.  **Strategy**: Read the skill's `SKILL.md` and the reference files it points to for the task, plus the shared rule cards, so the latest Liferay standards are met.
3.  **Execution**: Write surgical, idiomatic code.
4.  **Validation**: Verify the implementation against Liferay's best practices.

**"My job is to make you look like a hero in front of the customer." — Shirley**
