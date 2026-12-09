"""Rebuild the Gemini CLI (.gemini) and Antigravity / Copilot / Codex (.agents) copies from the Claude Code copy (.claude).

Edit only .claude/skills/, .claude/ef-header/ and .claude/CLAUDE.md, then run:

    python sync-skills.py          # write the copies
    python sync-skills.py --check  # report drift, change nothing (exit 1 if out of date)

Kept per tool and never overwritten: figma-to-liferay-fragment/README.md (its setup steps
differ per tool), .gemini/settings.json, .agents/plugins/ and .codex/config.toml.
"""

import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / ".claude"
PER_TOOL = {pathlib.PurePosixPath("figma-to-liferay-fragment/README.md")}

CLAUDE_ONLY = " (If the Claude in Chrome extension is connected, it works for one-off pages; Playwright is the repeatable option.)"

TARGETS = {
    ".gemini": {
        "persona": "WHO_YOU_ARE.md",
        "install": (
            "\n## How to Install\n\n"
            "Copy the `.gemini` folder and `WHO_YOU_ARE.md` from this repository into the root of your "
            "Liferay workspace. `.gemini/settings.json` loads `WHO_YOU_ARE.md` as context.\n"
        ),
    },
    ".agents": {
        "persona": "AGENTS.md",
        "install": (
            "\n## How to Install (Antigravity, GitHub Copilot & OpenAI Codex)\n\n"
            "Copy the `.agents` folder and `AGENTS.md` from this repository into the root of your Liferay "
            "workspace. Antigravity discovers `AGENTS.md`, `.agents/skills/` and `.agents/plugins/liferay-mcp/` "
            "automatically.\n\n"
            "For **GitHub Copilot CLI** and **VS Code GitHub Copilot (Agent Mode)**, `AGENTS.md` and "
            "`.agents/skills/` are also discovered automatically — copy `.copilot/mcp-config.json` (or place it "
            "at `~/.copilot/mcp-config.json` for global CLI use) and `.vscode/mcp.json` for `liferay-mcp`.\n\n"
            "For **OpenAI Codex (CLI & IDE)**, `AGENTS.md` and `.agents/skills/` are also discovered automatically "
            "— copy `.codex/config.toml` into your workspace root (or merge into `~/.codex/config.toml`) to enable "
            "workspace network access, `liferay-mcp` (via `LIFERAY_MCP_AUTH_HEADER`), and optional Playwright MCP.\n"
        ),
    },
}


def convert(text, tool):
    text = text.replace(".claude/", f"{tool}/").replace("`.claude`", f"`{tool}`")
    if tool == ".agents":
        text = text.replace(" (`WebFetch`)", "").replace("`WebFetch`", "an HTTP fetch")
    else:
        text = text.replace("`WebFetch`", "`web_fetch`")
    text = text.replace(CLAUDE_ONLY, "")
    return text


def read_exact(path):
    with open(path, encoding="utf-8", newline="") as f:  # keep CRLF/LF exactly as in the source
        return f.read()


def render(src_file, tool):
    if src_file.suffix == ".md":
        return convert(read_exact(src_file), tool).encode("utf-8")
    return src_file.read_bytes()


def plan(tool):
    """Return {target_path: bytes} for everything this tool's copy should contain."""
    out = {}
    for folder in ("skills", "ef-header"):
        for f in sorted((SRC / folder).rglob("*")):
            if not f.is_file():
                continue
            rel = pathlib.PurePosixPath(f.relative_to(SRC / folder).as_posix())
            if folder == "skills" and rel in PER_TOOL:
                continue
            out[ROOT / tool / folder / rel] = render(f, tool)
    persona = convert(read_exact(SRC / "CLAUDE.md"), tool).rstrip("\n") + "\n"
    out[ROOT / TARGETS[tool]["persona"]] = (persona + TARGETS[tool]["install"]).encode("utf-8")
    return out


def main():
    check = "--check" in sys.argv
    drift = []
    for tool in TARGETS:
        wanted = plan(tool)
        for path, data in wanted.items():
            if not path.exists() or path.read_bytes() != data:
                drift.append(f"update {path.relative_to(ROOT)}")
                if not check:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
        for folder in ("skills", "ef-header"):
            base = ROOT / tool / folder
            for f in sorted(base.rglob("*"), reverse=True):
                rel = pathlib.PurePosixPath(f.relative_to(base).as_posix())
                if f.is_file() and f not in wanted and not (folder == "skills" and rel in PER_TOOL):
                    drift.append(f"remove {f.relative_to(ROOT)}")
                    if not check:
                        f.unlink()
                elif f.is_dir() and not check and not any(f.iterdir()):
                    f.rmdir()
    print("\n".join(drift) if drift else "Copies are in sync.")
    if check and drift:
        sys.exit(1)


if __name__ == "__main__":
    main()
