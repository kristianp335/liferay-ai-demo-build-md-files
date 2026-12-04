# Liferay Cloud (`lcp` CLI)

Use when `lcp`, LXC, liferay.cloud or DXP Cloud is mentioned, an `LCP.json` exists in the workspace, or the user gives a `console.liferay.cloud` URL. "Deploy to dev/uat/prd" alone is **not** a cloud signal: those names also match local `configs/<env>/` folders.

## Establish Context

1. `lcp --version` — is the CLI installed?
1. `lcp remote` — is a default remote set?
1. Confirm the target `<project>-<env>` with the user (`lcp list` if unsure).

## Workflow

1. **Deploy:** `lcp deploy` (flags: `lcp deploy --help`). Server-side client extensions: `lcp deploy --extension <name>.zip` from `dist/` (`liferay-server-cx/references/LIFERAY_SERVER_CX_GUIDE.md`).
1. **Verify runtime health:** tail `lcp log` for the target service. A successful command exit is not success.

For anything else: `lcp --help`, `lcp <cmd> --help`, or <https://learn.liferay.com/w/dxp/cloud/reference/command-line-tool>.

## Gotchas

- `LCP.json` placement sets the deploy scope: at the repo root, `lcp deploy` deploys every service; from a service folder, only that one.
- Keep credentials and secrets out of the repo and out of the conversation.
