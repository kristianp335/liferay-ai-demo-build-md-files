# Liferay Docker Manager (`ldm`) Guide

[Liferay Docker Manager](https://github.com/peterrichards-lr/liferay-docker-manager) is a community CLI orchestrator for running Liferay Portal / DXP, PostgreSQL/MariaDB, Elasticsearch 8, Traefik SSL, and Client Extension containers via Docker Compose.

---

## 1. Where Things Live (Workspace vs. LDM Runtime)

Keep LDM's CLI and runtime projects **outside** your Liferay Workspace so your git repo stays clean and `ldm monitor` never watches its own runtime directories:

| What | Location |
| --- | --- |
| `ldm` CLI binary (v2.28.0+) | `~/liferay/ldm` (`%USERPROFILE%\liferay\ldm` on Windows) |
| LDM runtime projects & shared deployment folders | `~/ldm/<project>/` (`%USERPROFILE%\ldm\<project>\`) — holds `docker-compose.yml`, `deploy/`, `osgi/client-extensions/`, `osgi/modules/`, `files/`, `routes/`, `logs/` |
| Liferay Workspace (source + Shirley skills) | Your workspace repo (e.g. `~/repos/my-workspace`) — holds `gradle.properties`, `client-extensions/`, `modules/`, `themes/`, `fragments/`, `configs/`, `.gemini/`, `.agents/` |

When linked, Shirley builds artifacts inside the workspace and `ldm` atomically copies them into the external LDM project's `deploy/` and `osgi/` folders.

---

## 2. Recommended Full Setup (Do This Before Creating Projects)

Prerequisite: Docker running (Docker Desktop with WSL2 on Windows, Colima/OrbStack/Docker Desktop on macOS, or Docker Engine on Linux).

### Step A — Install `ldm` (No `sudo` Required on v2.28.0+)

**Windows (PowerShell):**

```powershell
# v2.28.0+ installer (or download ldm-windows.exe from releases/latest for earlier versions)
irm https://github.com/peterrichards-lr/liferay-docker-manager/releases/latest/download/install.ps1 | iex
```

**macOS / Linux / WSL2:**

```bash
curl -fsSL https://github.com/peterrichards-lr/liferay-docker-manager/releases/latest/download/install.sh | sh
```

### Step B — Recommended Prerequisites & Shared Infrastructure

Recommend every SE runs these once from their external LDM folder (`~/ldm` or `%USERPROFILE%\ldm`) **before** running `ldm link` or `ldm run` so projects automatically pick up SSL routing, global Elasticsearch 8, tab-completion, and public sharing:

1. **OpenSSL on `PATH`** (needed for local SSL certs):
   - **macOS / Linux:** pre-installed.
   - **Windows:** Git for Windows already ships `C:\Program Files\Git\usr\bin\openssl.exe` — add `C:\Program Files\Git\usr\bin` to your user `PATH` if `ldm doctor` reports OpenSSL missing.
2. **Global Search & baseline config (`common/`):**
   ```bash
   ldm init-common
   ```
3. **Global Traefik SSL proxy + shared Elasticsearch 8:**
   ```bash
   ldm infra-setup --search
   ```
4. **Shell tab-completion (PowerShell / bash / zsh):**
   ```bash
   ldm setup-completion
   ```
5. **`lfr-tunnel` client (for public demo sharing with `ldm share`):**
   - **Windows (PowerShell):** `irm https://tunnel.lfr-demo.se/install.ps1 | iex` (installs to `%USERPROFILE%\liferay\lfr-tunnel\lfr-tunnel.exe`, the endpoint-protection-approved path)
   - **macOS / Linux:** `curl -fsSL https://tunnel.lfr-demo.se/install.sh | sh` (installs to `~/liferay/lfr-tunnel/lfr-tunnel`)
   - *Corporate EDR fallback:* If host binaries are blocked, use `--share-provider lfr-tunnel-docker` (zero-install Docker sidecar).
6. **Verify everything is healthy:**
   ```bash
   ldm doctor
   ```

---

## 3. Link an Existing Liferay Workspace

Run from your external LDM folder (e.g. `~/ldm` or `%USERPROFILE%\ldm`), pointing at your Liferay Workspace:

```bash
mkdir -p ~/ldm && cd ~/ldm
ldm link /path/to/your-liferay-workspace --no-monitor
```

- Pass `--no-monitor` in scripts or AI sessions so the command returns instead of blocking on the file watcher.
- Start live watch/hot-reload in a dedicated terminal whenever you want auto-builds on save:

```bash
ldm monitor /path/to/your-liferay-workspace
```

- For a standalone instance without a workspace (uses pre-warmed DB/search/OSGi seed):

```bash
ldm run my-project -y
```

---

## 4. Daily Commands

| Task | Command |
| --- | --- |
| Check environment | `ldm doctor` |
| Start / resume stack | `ldm run <project> -y` (add `--vanilla` to skip seed) |
| Wait until fully ready (logs + HTTP + CPU settled) | `ldm wait <project>` |
| Show URL & admin credentials | `ldm info <project> --credentials` |
| Tail logs | `ldm logs -f <project>` |
| Deploy built artifacts from workspace | `ldm deploy <project>` (or `ldm monitor`) |
| Remove deployed module or Client Extension | `ldm undeploy <project> <name>` (`--dry-run` supported) |
| Snapshot DB + Document Library + ES index | `ldm snapshot <project>` |
| Restore snapshot | `ldm restore <project>` |
| Export / import portable `.ldmp` archive | `ldm package <project>` / `ldm import <file>.ldmp` |
| Public demo tunnel (`lfr-tunnel`) | `ldm share start <project>` / `ldm share stop <project>` |
| Stop gracefully (180s grace period for OSGi state) | `ldm stop <project>` (or `ldm down <project>`) |

---

## 5. Client Extensions, Fragments & `liferay-mcp`

- **Client Extensions (`client-extensions/`):** LDM builds server-side Client Extension containers automatically, converts `LCP.json` probes into Docker healthchecks, and wires OAuth2 credentials via the shared bidirectional routes tree (`LIFERAY_ROUTES_DXP` and `LIFERAY_ROUTES_CLIENT_EXTENSION` mounted at `/etc/liferay/lxc/routes`).
  - **Never mount over `/opt/liferay/routes`** in a `liferay/node-runner` Client Extension container — that path holds the app's own route handlers.
- **Fragment collections (`fragments/`):** Zips containing `liferay-deploy-fragments.json` are routed to the LDM project's `deploy/` folder, or you can import them via Site Builder → Page Fragments as usual.
- **Enabling `liferay-mcp` & feature flags:** Put `feature.flag.LPD-63311=true` in `configs/local/portal-ext.properties` (synced on `ldm run`/`ldm link`) or configure via `ldm config` / `ldm env`, then restart the project. Once running at `http://localhost:8080` (or the Traefik hostname), `liferay-mcp` and all HTTP-based Shirley skills work identically to a local Tomcat bundle.

---

## 6. Optional: Connecting `ldm mcp` Alongside `liferay-mcp`

LDM ships a built-in FastMCP server (`ldm mcp`, `stdio` transport) that complements `liferay-mcp`:
- **`liferay-mcp` (HTTP):** Liferay Headless, Objects, Commerce, and portal APIs.
- **`ldm-mcp` (stdio):** `get_projects`, `get_logs` (with regex/level filtering), `get_config`, `start_project`, `stop_project`, `restart_project`, `get_cli_help` (with a built-in circuit breaker of 5 mutating calls per 300s).

Keep `ldm-mcp` opt-in in your local client config so teammates without `ldm` installed do not hit startup errors:

**Claude Code (`.mcp.json`) / VS Code (`.vscode/mcp.json`) / Copilot (`~/.copilot/mcp-config.json`):**

```json
{
  "mcpServers": {
    "ldm-mcp": {
      "command": "ldm",
      "args": ["mcp"]
    }
  }
}
```

**OpenAI Codex (`.codex/config.toml` or `~/.codex/config.toml`):**

```toml
[mcp_servers.ldm-mcp]
command = "ldm"
args = ["mcp"]
```

**Antigravity:** Add a local plugin under `.agents/plugins/ldm-mcp/` (or user-level MCP settings) with `"command": "ldm", "args": ["mcp"]`.
