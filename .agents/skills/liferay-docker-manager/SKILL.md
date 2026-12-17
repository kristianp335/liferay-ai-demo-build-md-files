---
name: liferay-docker-manager
description: Optional local Docker runtime for Liferay DXP/Portal using Liferay Docker Manager (ldm). Use when the user chooses LDM over a local Blade/Tomcat bundle or Liferay PaaS — covers installing ldm outside the workspace, linking a Liferay Workspace, deploying Client Extensions and modules, snapshots, public share tunnels, and optional ldm mcp setup.
---

# Liferay Docker Manager (`ldm`) — Optional Runtime

LDM is an **optional** local Docker runtime alongside local Blade/Tomcat bundles and Liferay Cloud PaaS. Never assume LDM is the active runtime — **always ask the user which runtime they are using** (local Blade/Tomcat, LDM Docker, or Liferay PaaS) before running deploy or server commands.

Read [references/LDM_GUIDE.md](references/LDM_GUIDE.md) before running LDM commands.

## Key Rules

- **Installed outside the workspace:** LDM installs as a standalone CLI in `~/liferay/ldm` (`%USERPROFILE%\liferay\ldm` on Windows). Never clone the `liferay-docker-manager` source repo into your Liferay Workspace (its own `.agents/` and `AGENTS.md` are for contributing to LDM and would collide with Shirley).
- **Runtime & shared deployment folders live outside the workspace:** Run `ldm` from a separate directory (e.g. `~/ldm` or `%USERPROFILE%\ldm`) and link your workspace with `ldm link <workspace-path>`. All Docker runtime folders (`docker-compose.yml`, `deploy/`, `osgi/`, `files/`, `routes/`, `logs/`) stay outside your git workspace; `ldm` syncs built artifacts from your workspace into them automatically.
- **No skill overwrites:** `ldm` never touches `.agents/`, `.agents/`, `.gemini/`, or `AGENTS.md`.
- **Opt-in `ldm mcp`:** LDM ships a built-in FastMCP server (`ldm mcp`, stdio) that works alongside `liferay-mcp` (HTTP). Keep it opt-in so non-LDM users are not affected; see [references/LDM_GUIDE.md](references/LDM_GUIDE.md) for copy-paste configs.
- **Ask before restarting or changing `portal-ext.properties` / Docker stacks.**
