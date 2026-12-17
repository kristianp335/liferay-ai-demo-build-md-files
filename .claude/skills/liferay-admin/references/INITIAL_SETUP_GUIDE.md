# Liferay Workspace: Setup and Ground Rules

## Establish the Context First

Read `gradle.properties` in the workspace root:

- `liferay.workspace.product` — the release. **7.4 and later:** prefer client extensions, fragments and objects; suggest OSGi modules only when those cannot do the job. **Before 7.4:** OSGi modules.
- `liferay.workspace.environment` — the active `configs/<env>/` (default `local`).
- Gradle dependencies must match `target.platform.version`.

## Runtime Choice (Ask First)

Always ask the user which runtime they are using before starting the server or deploying: **local Blade/Tomcat** (below), **Liferay Docker Manager (`ldm`)** (optional — see the `liferay-docker-manager` skill; installed and stored outside the workspace), or **Liferay Cloud PaaS** (`LXC_CLOUD_PROJECT_GUIDE.md`).

## New Workspace (Local Blade/Tomcat)

1. No `gradle.properties` / `settings.gradle` in the root → the user runs `blade init -v <version>`.
1. `blade server init` downloads the Tomcat bundle into `bundles/`.
1. `blade server start` (`-t` tails the log, `-d` debug mode on port 8000; `blade server run` runs in the foreground). Wait for `Server startup in [X] ms` in `bundles/tomcat/logs/catalina.out` and a working login at `http://localhost:8080` before building anything.

Use `blade` by default and `blade gw <task>` for Gradle tasks (`gradlew` is in the workspace root). Never rename the workspace root folder.

## Key Paths

| What | Where |
| --- | --- |
| Logs | `bundles/tomcat/logs/` |
| Properties (source) | `configs/common/`, `configs/<env>/` |
| OSGi configs | source `configs/<env>/osgi/configs/`, runtime `bundles/osgi/configs/` |
| Deployed client extensions | `bundles/osgi/client-extensions/` |
| Modules / client extensions | `modules/`, `client-extensions/` |

## MCP Server

Enable it with `feature.flag.LPD-63311=true` in `configs/local/portal-ext.properties`, then restart. Connection and use: `liferay-mcp/SKILL.md`.

## Where to Look Things Up

- Documentation: the [liferay-learn](https://github.com/liferay/liferay-learn) repository (`docs/dxp/latest/en/...`); search it with `site:github.com/liferay/liferay-learn <topic or error>`.
- Working samples: `https://github.com/liferay/liferay-portal/tree/master/workspaces/liferay-sample-workspace/client-extensions`. On a CE release, use the matching tag (`/tree/7.4.3.132-ga132`) instead of `master`.
