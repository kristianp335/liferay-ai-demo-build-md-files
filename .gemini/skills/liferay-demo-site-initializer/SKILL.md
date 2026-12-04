---
name: liferay-demo-site-initializer
description: OPT-IN ONLY. Orchestrate a complete, repeatable Liferay demo site packaged as a Site Initializer (objects, business logic, fragments, pages, roles, theme). Use ONLY when the user explicitly asks to "package a full demo", "build a site initializer", "create a repeatable site" or "build a site". Never use it by default for individual components.
---

# Build Site

The user describes the site; this skill runs the phases in order and points to the reference for each. Paths below are relative to `.gemini/skills/`; `rules/` means `liferay-shared/rules/`.

The file format of the initializer tree is `rules/site-initializer-format.md`. Read it before Phase 4.

## Standing Requirements

These hold on every site build whether or not the user asks for them.

1. **Everything ships in the workspace, reproducible from a clean environment.** Do not satisfy a request for data, pages, fragments, or styling by mutating only the running instance — write it into the tree first, then apply it. A site that cannot be rebuilt from what is checked in is not finished, however correct it looks in the browser.

	**A whole site cannot be one project.** `siteInitializer` is `batch`; `themeCSS` is `frontend`; handlers are `microservice`; those three can never share a `client-extension.yaml`. The initializer project carries the `siteInitializer` plus **exactly one** `oAuthApplicationHeadlessServer` and nothing else — a theme or an `objectAction` added to it fails at `createClientExtensionConfig`, *after* the assemble tasks have already printed success. See `rules/client-extension-types.md` → "Which Types May Share a Project".

	Prefer to express the site's look through what the initializer tree can carry — style book, master page, fragment CSS, `layout-set` settings — because a `themeCSS` CET cannot be *selected* from the tree and reverts to unselected on every reprovision. Add a sibling theme project only when something has no other home, and say plainly that it needs a manual selection step.

1. **Objects are the data layer.** Model entities as Liferay Object definitions. Do not use web content structures or a Service Builder module for structured application data, even when `modules/` exists.

1. **Verify by rendering, not by status code.** A page returning 200 with an empty content area is the most common silent failure. Fetch each page and confirm its fragments produced markup before reporting success.

1. **Verify as the audience.** When a flow is meant for unauthenticated visitors, exercise it without a session cookie. An admin check hides missing Guest permissions (`rules/guest-access.md`).

1. **Report what does not work.** Name every placeholder, skipped step, and unverified claim.

## Workflow

Skip phases the user has not requested; do not add phases they have not asked for.

### Phase 0: Scope Confirmation

Confirm with the user before building:

1. **Site name**
1. **Objects** — entity names, key fields, relationships
1. **Pages** — list and purpose
1. **Roles** — named roles and their intended access
1. **Theme** — any color, font, or visual requirement (optional)
1. **Audience** — anonymous visitors or signed in users. This decides every verification step. An admin only demo needs no Guest grants and must be checked **signed in**; a public site needs `resource-permissions.json` and must be checked **signed out**. Ask; do not infer it from the fact that a page is public.

#### Settle the Reprovision Surface Before the First Provision

**This is the largest time sink in a site build.** The initializer runs only at site creation, so many changes cost a delete and redeploy cycle. The *number* of cycles is decided here.

| Change | Cost after the first provision |
| --- | --- |
| Object definition, field, relationship, entry data | **Live** — `object-admin` API, no reprovision (also update the tree) |
| Theme CSS client extension | **Live** — `blade gw deploy` |
| Fragment HTML / CSS / JS, or a new fragment | **Reprovision** |
| New page, or recomposing an existing one | **Reprovision** |
| Adding or changing a master page | **Reprovision, and it rewrites every page definition** |
| Style book, navigation menu, layout set settings | **Reprovision** |

Before writing the first fragment, answer these — each wrong guess is one cycle:

- **Is there a master page?** Retrofitting one later touches every `page-definition.json` (each needs `settings.masterPage.key` and `version: 1.1`). If the site has a branded header or footer, build it in Phase 5.
- **What is the complete page list**, including non-navigation pages: thank you, confirmation, error, "no results". A form almost always implies a landing page.
- **Which fragments carry JavaScript**, and have they been checked for timezone, permissions, and number parsing (trap table below)?
- **Does the theme need anything the tree cannot express?** `themeCSS` is a sibling project and cannot be selected from the tree.

#### Trap Preflight

Each of these builds, deploys, and renders — the defect only shows on close reading.

| Trap | Rule |
| --- | --- |
| `fragment.json` `"type"` | Always `"component"`. `"section"` breaks the whole `headless-admin-fragment` listing with `400 Invalid enum value` |
| Literal text override | A `fragmentFields` literal replaces the editable's inner `<h1>`/`<h2>`, so tag-only CSS selectors miss it (`liferay-ui-fragments/references/THEME_AND_DESIGN_GUIDE.md`) |
| `DateTime` in fragment JS | Use the **UTC** getters, or times shift into the visitor's timezone |
| Site wide heading font | Content fragments must not declare `font-weight` on headings the master rule owns |
| Reserved object field names | `status` is taken — use `<entity>Status`. Inside an initializer this rolls back the entire site |

### Phase 1: Prerequisites

Check the flags the workflow needs (`rules/feature-flags-catalog.md`, procedure in `liferay-admin/references/FEATURE_FLAGS_GUIDE.md`):

| Scenario | Required Flags |
| --- | --- |
| Site pages via API | `LPD-35443` |
| Fragment composition via API | `LPD-39244` |
| Object entry permissions | `LPD-17564` |
| MCP transport | `LPD-63311` |

Report the gap table. Enable flags only after explicit user confirmation, then restart Tomcat.

### Phase 2: Transport Selection

Probe for the MCP server (2026.Q1+ serves `/o/mcp`; 2025.Q4 served `/o/mcp/sse`):

```bash
curl \
	--head \
	--silent \
	--url "http://localhost:${PORT}/o/mcp"
```

- **2xx**: use the `liferay-mcp` tools for API calls (`liferay-mcp/SKILL.md`).
- **Otherwise**: use `curl` with Basic auth.

### Phase 3: Data Model

Author each object **in the tree**, as `list-type-definitions/`, `object-definitions/`, `object-relationships/`, `object-actions/` and `object-entries/` files (format and handler order: `rules/site-initializer-format.md` → "Objects and Picklists"). Field-level detail and payload examples: `liferay-data-apis/references/OBJECT_DEFINITION_CREATION_AND_POPULATION.md`.

For business logic, pick the trigger and executor from `rules/object-actions-catalog.md`. CET-backed actions are a separate `microservice` project (`liferay-server-cx`).

### Phase 4: Site Initializer Scaffold

Create the `siteInitializer` CET project with its OAuth entry (`rules/site-initializer-format.md` → "`client-extension.yaml` for the Initializer"). Populate it in Phases 5–8, then provision in Phase 9.

### Phase 5: Fragments

For each layout section the pages need (fragment rules: `liferay-ui-fragments`):

1. Create the fragment **inside the tree** at `site-initializer/fragments/group/<collection-key>/fragments/<fragment-name>/` (note the required `fragments/` level). For the initial build, content may be hardcoded; later iterations bind it to objects.
1. Record each fragment's `key` (its directory name) for Phase 6 — page definitions reference it as `fragment.key` with `siteKey: "[$GROUP_KEY$]"`.

### Phase 6: Pages

For each page (`rules/page-types.md`, `rules/site-initializer-format.md`):

1. Write `site-initializer/layouts/<NN-page-name>/page.json`.
1. Write `page-definition.json` composing the page from Phase 5 fragment keys.
1. Add the navigation menu (`site-navigation-menus.json`) and `layout-set/public/metadata.json`.

### Phase 7: Theme and Design (Optional)

When the user gave visual requirements (`liferay-ui-fragments/references/THEME_AND_DESIGN_GUIDE.md`):

1. Create the style book and the master page with header and footer fragments in the tree.
1. Only if needed, add a sibling `themeCSS` project and flag the manual selection step.

### Phase 8: Roles and Permissions

For each role (`liferay-data-apis/references/ROLES_PERMISSIONS_GUIDE.md`): add it to `roles.json`, grant object permissions in `resource-permissions.json` (mind `scope`), and set page permissions in `page.json`.

### Phase 9: Provision the Site

Deploy the CET. A `siteInitializer` that declares `siteExternalReferenceCode` creates the site on deploy:

```bash
cd client-extensions/<site-init-name> && blade gw deploy
```

Confirm the initializer ran (`grep --count "Initializing <Site Name>" bundles/tomcat/logs/catalina.out` must increase), then check the handler timings per `rules/site-initializer-format.md` → "Verifying What the Initializer Actually Did". Do not use `POST /sites` with a template key; it is unreliable.

### Phase 10: Verification

```bash
# Site exists

curl \
	--silent \
	--url "http://localhost:${PORT}/o/headless-admin-site/v1.0/sites/<site-erc>" \
	--user "test@liferay.com:test" \
	| jq '{externalReferenceCode, name}'

# Pages exist

curl \
	--silent \
	--url "http://localhost:${PORT}/o/headless-admin-site/v1.0/sites/<site-erc>/site-pages" \
	--user "test@liferay.com:test" \
	| jq '[.items[] | {name, friendlyUrlPath, type}]'

# Object definitions published

curl \
	--silent \
	--url "http://localhost:${PORT}/o/object-admin/v1.0/object-definitions?filter=status%20eq%20%27approved%27" \
	--user "test@liferay.com:test" \
	| jq '[.items[] | {name, status}]'

# Probe each page — a 200 alone does not mean it rendered

curl \
	--silent \
	--url "http://localhost:${PORT}/web/<site-friendly-url>" \
	| grep --count "<fragment-marker-or-known-content>"
```

Where the site serves unauthenticated visitors, repeat the critical path with no credentials and no cookie jar.

Report: objects, pages, roles, site URL, and anything left placeholder or unverified.

## Iterating on the Site

The tree stays the source of truth: edit the source files first, then apply by the cheapest reliable path (the reprovision table in Phase 0).

| Prompt Intent | Source Edit | How to Apply |
| --- | --- | --- |
| "Give me a unified theme" | style book, master page (+ optional `themeCSS` project) | Reprovision; `themeCSS` via `blade gw deploy` |
| "Replace the hardcoded list with an object" | `object-definitions/` + `object-entries/` | `object-admin` API live, then reprovision for the page change |
| "Edit / restyle a fragment" or "Add a new fragment" | `fragments/group/<key>/...` | Reprovision |
| "Add a page" / recompose a page | `layouts/<NN>/page*.json` | Reprovision |

Reprovision = delete the site by ERC, then redeploy the initializer (commands and the `reprovision.sh` script: `rules/site-initializer-format.md` → "Provisioning and Iteration"). Object definitions and entries are company scoped, so runtime data survives.

## Handling Partial Failures

1. Show the error and the raw API response or log lines.
1. Diagnose (missing flag, validation error, reserved name rollback, unreachable endpoint).
1. Ask whether to retry, skip, or abort. Do not run phases that depend on a failed one.
