---
name: liferay-mcp
description: Expert guidance for interacting with the Liferay MCP Server (liferay-mcp). Use this skill to correctly discover, inspect, and invoke Liferay Headless, Object, and Commerce APIs against a live Liferay instance, inspect OpenAPI schemas, or make real-time environment changes.
---

# liferay-mcp

The `liferay-mcp` server exposes a live Liferay instance's Headless APIs as tools. Use it to confirm exact paths and payloads instead of guessing, and to make changes directly.

## Connection

- Enable feature flag `LPD-63311` on the instance.
- Endpoint: `/o/mcp` on 2026.Q1+ (Streamable HTTP); `/o/mcp/sse` on 2025.Q4 (SSE).
- The client config reads `LIFERAY_MCP_URL` (e.g. `http://localhost:8080/o/mcp`) and `LIFERAY_MCP_BASIC_AUTH` (Base64 of `email:password`) from the environment / `.env`. Use real credentials, not `test@liferay.com:test`, on any shared instance.

## Current Releases: Tool Sets

Each Headless module is a **tool set** (`object-admin-v1.0`, `headless-delivery-v1.0`, `headless-admin-user-v1.0`, `headless-commerce-admin-catalog-v1.0`, …), and each published custom object is one too (`c-<plural>`, e.g. `c-contactprofiles`). Always go in this order:

1. **`getToolSetsPage`** — list the tool sets and pick the one for the task.
1. **`getToolSetToolSetNameToolSummariesPage`** (`toolSetName`) — list its tools (one per endpoint) and pick one.
1. **`getToolSetToolSetNameTool`** (`toolSetName`, `toolName`) — read the tool's `inputSchema`. Never skip this.
1. **`postToolSetToolSetNameToolInvoke`** (`toolSetName`, `toolName`, `body`) — build `body` to match the `inputSchema` exactly. When the schema has a `body` property, the request payload stays nested under `body`, with path and query parameters beside it: `{"body": {...}, "itemId": "123"}`.

The `getToolSetsPage` result is large; search it for the module name rather than reading all of it.

## Older Releases: Three Tools

Some instances (2025.Q4 era) expose instead: `get-openapis` (discover modules and their OpenAPI URLs) → `get-openapi` (inspect one spec) → `call-http-endpoint` (call it, with a path relative to the `/o` prefix, e.g. `/headless-object/v1.0/object-definitions`, no host and no second `/o`). Use whichever set the connected server lists.

## Rules

- **No batch or bulk endpoints through MCP** (`/batch`, `export-batch`, …); they time out. Do individual calls, or use a batch client extension.
- **Confirm the target before mutating.** Check which instance `LIFERAY_MCP_URL` points to before any create, update or delete, and ask before destructive changes.
- Base paths, flags and OAuth scopes are not in the specs: see `liferay-shared/rules/headless-apis.md`.
