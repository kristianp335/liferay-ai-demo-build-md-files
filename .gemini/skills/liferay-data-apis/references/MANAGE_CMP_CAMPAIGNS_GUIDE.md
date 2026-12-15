# CMP Campaigns (Content Marketing Platform)

CMP is a separately licensed Liferay product for planning editorial work on top of CMS. A **Project** (`CMPProject`) is a campaign; a **Task** (`CMPTask`) is one unit of work inside it, optionally assigned to a user, with a due date and a state.

Everything below was verified live on 2026.q3.2 (2026-09-08) over REST, and cross-checked with the reporting endpoints, unless marked otherwise. The scope and link rules were read from records on a 2026.Q3.1 portal (2026-11-18). The create flow, task links, personas and content coverage were run end to end on a local 2026.Q4.1 bundle (2026-12-14), every write through `liferay-mcp`. The Control Panel UI path was not captured.

Before building a custom object to track editorial work, check whether CMP already covers it.

## Modeling Decision

| Need | Use |
| --- | --- |
| Plan who produces or refreshes which piece of content, by when | CMP Project + Tasks (this guide) |
| The content itself (structures, entries, Spaces) | `MANAGE_CMS_GUIDE.md` |
| A transactional record unrelated to content production | A plain object (`OBJECT_DEFINITION_CREATION_AND_POPULATION.md`) |

A Task can name work that does not exist yet (a white paper still to be written). Attaching a real content item goes through `CMPTaskLink` / `CMPProjectLink` (step 5).

## Prerequisites — a License, Not a Feature Flag

CMP is gated by a **DXP module license**, not a `feature.flag.*`. Without a valid license, the day's log shows, for every CMP bundle:

```text
ERROR [...][AppResolverHook:115] Unable to resolve com.liferay.headless.cmp.impl: This application does not have a valid license
```

The bundles are `com.liferay.headless.cmp.api` / `.client` / `.impl`, `com.liferay.site.cmp.site.initializer`, and `com.liferay.site.initializer.cmp`. When they end `STARTED`, CMP is available; check with `GET /o/headless-cmp/v1.0/openapi.json` → `200`. Otherwise the fix is Control Panel → License Manager.

CMP sits on the CMS module, so on 2026.Q1 and 2026.Q2 its APIs also need the feature flag `LPD-17564` (`MANAGE_CMS_GUIDE.md`).

## Module Map

| Purpose | Surface |
| --- | --- |
| Project, Task, and Link CRUD | Object entry REST at **custom** `restContextPath`s (below), not `/o/c/<plural>` |
| Read-only reporting and lookups | `/o/headless-cmp/v1.0/...` (own `openapi.json`) |
| `state` picklist | `headless-admin-list-type`, list type definition ERC `L_CMP_STATES` |

| Object `name` | ERC | `scope` | `restContextPath` |
| --- | --- | --- | --- |
| `CMPProject` | `L_CMP_PROJECT` | `depot` | `/o/cmp/projects` |
| `CMPTask` | `L_CMP_TASK` | `depot` | `/o/cmp/tasks` |
| `CMPProjectLink` | `L_CMP_PROJECT_LINK` | `depot` | `/o/cmp/project-links` |
| `CMPTaskLink` | `L_CMP_TASK_LINK` | `depot` | `/o/cmp/task-links` |

- The four definitions live in the object folder `L_CMP_PROJECT_MANAGEMENT_DEFINITIONS`.
- **The paths are `/o/cmp/…`:** `/o/c/cmpprojects` and `/o/c/cmptasks` answer `404`. Read `restContextPath` from `GET /o/object-admin/v1.0/object-definitions/by-external-reference-code/<ERC>`.
- **Every collection is scoped.** `GET /o/cmp/projects` without a scope answers `409 "Conflict with getObjectEntriesPage"`. The `/scopes/<scope>` segment takes the project space's group id (`scopeId`), its ERC, or its group key (`scopeKey`); all three returned the same tasks (2026.Q3.1).

Key fields:

- **`CMPProject`:** `title` (required, drives `friendlyUrlPath`), `description` (rich text: plain newlines collapse into one paragraph, so send `<p>` paragraphs), `dueDate` (`"YYYY-MM-DD"` on write, read back as `…T00:00:00.000Z`), `state` (defaults to `notStarted`), `completionRate`, and two User relationships, written with a plain numeric user id (`r_userToCMPProjectManager_userId`, `r_userToCMPProjectSponsor_userId`) or, verified on 2026.Q4.1, with the user's ERC (`r_userToCMPProjectManager_userERC`, `r_userToCMPProjectSponsor_userERC`). `completionRate` is computed from the Task states: 3 of 8 Tasks `done` gave `37`.
- **`CMPTask`:** `title` (required), `description`, `dueDate`, `state`, the required parent FK `r_cmpProjectToCMPTasks_c_cmpProjectId` (the Project's numeric entry `id`), and `assignTo` (business type `Assignee`, see below).

## Workflow

### 1. Create the Project — Unscoped, It Creates Its Own Depot

Unlike a CMS content structure, whose Space must exist first, **creating a `CMPProject` provisions a brand new asset library just for it**. So the create call takes no scope, and there is no field to target an existing Space:

```bash
curl \
	--data '{
		"description": "<Description>",
		"dueDate": "2026-10-31",
		"r_userToCMPProjectManager_userId": <user-id>,
		"title": "<Campaign Title>"
	}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/cmp/projects/" \
	--user "test@liferay.com:test"
```

Keep two values from the response:

- **`id`** — the Project's entry id, which Tasks put in their FK;
- **`scopeId`** — the new depot, which Tasks are created under.

They are different numbers and easy to swap.

- **The project space** is an asset library of `type: "Project"`, named after the Project's title (a Project created without a title gets a space named after a random key, such as `l7cEtdaI`). The response also carries it as `scopeKey` and `systemProperties.scope.externalReferenceCode`.
- **Finding Projects:** list the asset libraries of type `Project` (`GET /o/headless-asset-library/v1.0/asset-libraries?pageSize=100`), then `GET /o/cmp/projects/scopes/<siteId>` on each.
- **A project space can be empty.** Deleting a Project leaves its space behind, so an asset library of type `Project` does not prove a Project exists.
- `state` can be sent as `{"key": "inProgress"}` on create; the `PATCH` in step 4 also accepts the bare key.

### 2. Create the Tasks — Scoped to the Project's Depot

A bare `POST /o/cmp/tasks/` returns `409 "Conflict with postObjectEntry"`. Create each Task under the Project's `scopeId`:

```bash
curl \
	--data '{
		"assignTo": {"externalReferenceCode": "<user-erc>", "type": "User"},
		"description": "<Description>",
		"dueDate": "2026-10-15",
		"r_cmpProjectToCMPTasks_c_cmpProjectId": <project-id>,
		"title": "<Task Title>"
	}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/cmp/tasks/scopes/<project-scope-id>" \
	--user "test@liferay.com:test"
```

- **Upsert by ERC** with `PUT /o/cmp/tasks/scopes/<project-scope>/by-external-reference-code/<task-erc>` (the `liferay-mcp` tool `cmp-tasks` → `putScopeScopeKeyByExternalReferenceCode`), verified on 2026.Q4.1.
- **Point to the Project with flat fields only:** `r_cmpProjectToCMPTasks_c_cmpProjectId`, `r_cmpProjectToCMPTasks_c_cmpProjectERC` and `cmpProjectToCMPTasksERC` (the same ERC). **Never send the nested `cmpProjectToCMPTasks` object**, even though the schema (and the MCP tool) marks it required. The deserializer then tries to create or update the Project in the same request: `400 "No value was provided for required object field 'title'"` when fields are missing, `500` when they are all present.
- In the 2026.Q4.1 run the assignees were first added to the project space (`PUT /o/headless-asset-library/v1.0/asset-libraries/<project-space>/user-accounts/<user>`). Whether assignment needs it was not tested.

### 3. Assign — `assignTo` Takes a User ERC, Never an Id

`assignTo` is stored as a `Long`, but no numeric shape persists. Resolve the user's ERC first:

```bash
curl \
	--silent \
	--url "http://localhost:${PORT}/o/headless-admin-user/v1.0/user-accounts/<user-id>?fields=externalReferenceCode" \
	--user "test@liferay.com:test"
```

Then send `{"assignTo": {"externalReferenceCode": "<user-erc>", "type": "User"}}`. The response shows the resolved assignee (`externalReferenceCode`, `name`, `type`), and it survives a follow-up GET.

These shapes all return `200` and read back as `"assignTo": {}`:

- `<user-id>` (a bare integer)
- `{"id": …}`
- `{"userId": …}`
- `{"classPK": …}`
- `{"classPK": …, "className": "com.liferay.portal.kernel.model.User"}`

`{"id": …, "type": "User"}` returns `400`. Do not retry any of them.

`GET /o/headless-cmp/v1.0/task-assignees?search=&type=` lists candidate assignees for a picker. Its `id` and `type` are for display, not a write shape.

### 4. Move a Task Between States

```bash
curl \
	--data '{"state": "inProgress"}' \
	--header "Content-Type: application/json" \
	--request PATCH \
	--silent \
	--url "http://localhost:${PORT}/o/cmp/tasks/<task-id>" \
	--user "test@liferay.com:test"
```

`L_CMP_STATES` has exactly four keys: `notStarted`, `inProgress`, `blocked`, `done`. There is no "To Do" or "In Review". Map the request's vocabulary onto these four rather than adding picklist entries the UI may not support.

### 5. Link Content to a Project or Task

A `CMPProjectLink` or `CMPTaskLink` is stored in the project space and points to an asset in **any** Space with three fields:

| Field | Holds |
| --- | --- |
| `className` | The target's type: `com.liferay.object.model.ObjectDefinition#<short code>` |
| `classExternalReferenceCode` | The target asset's ERC (for a Basic Document, the document entry's ERC) |
| `groupExternalReferenceCode` | The ERC of the Space **where the target lives**: another Space's ERC for a shared asset, the project space's for a local one |

```json
{
	"classExternalReferenceCode": "<asset-erc>",
	"className": "com.liferay.object.model.ObjectDefinition#Z7P5",
	"cmpTaskToCMPTaskLinksERC": "<task-erc>",
	"groupExternalReferenceCode": "<asset-space-erc>",
	"r_cmpTaskToCMPTaskLinks_c_cmpTaskERC": "<task-erc>",
	"r_cmpTaskToCMPTaskLinks_c_cmpTaskId": <task-id>
}
```

Post it to `/o/cmp/task-links/scopes/<project-scope>`, or upsert it by ERC (`cmp-task-links` → `putScopeScopeKeyByExternalReferenceCode`). A Project link uses `r_cmpProjectToCMPProjectLinks_c_cmpProject{Id,ERC}` and `cmpProjectToCMPProjectLinksERC`, posted to `/o/cmp/project-links/scopes/<project-scope>`. As with Tasks, send only the flat pointers, never the nested relationship object.

- **`className` must use the definition's generated short code** (`#Z7P5`), read from `className` in `GET /o/object-admin/v1.0/object-definitions/by-external-reference-code/<ERC>` (`L_CMS_BASIC_DOCUMENT`, `L_CMS_BASIC_WEB_CONTENT`, or a custom structure's ERC). Neither `…ObjectDefinition#L_CMS_BASIC_DOCUMENT` nor `com.liferay.document.library.kernel.model.DLFileEntry` works.
- **A wrong `className` gives no error.** The create answers `200`, but the CMP UI cannot match the class and renders the asset blank.
- **Short codes differ between databases.** Look them up on each portal.
- Verified on 2026.Q4.1 with links to custom structures, Basic Web Content and Basic Documents, including assets in another Space.

## Personas, Funnel Stages and Content Coverage (Verified on 2026.Q4.1)

- **Two system vocabularies in the CMS site (`L_CMS`) drive them:** `L_CMP_PERSONAS` (generic B2B categories `L_CMP_PERSONAS_DECISION_MAKER`, `…_CHAMPION`, `…_TECHNICAL_EVALUATOR`, `…_END_USER`) and `L_CMP_FUNNEL_STAGE` (`…_AWARENESS`, `…_CONSIDERATION`, `…_DECISION`, `…_RETENTION`). Add business personas as categories of the Personas vocabulary, upserted by ERC (`putTaxonomyVocabularyTaxonomyCategoryByExternalReferenceCode`, with `name_i18n` and `description_i18n`).
- **Assign them to the Project** with a `PATCH` of the Project and `taxonomyCategoryIds`: personas and stages in one list, which replaces the previous list.
- **Content coverage** (`GET /o/headless-cmp/v1.0/projects/{projectId}/content-coverage`) lists the Project's personas and stages and counts the **linked assets** (unique, across Tasks) per persona × stage, from the categories **on the assets**. Untagged assets fall into one bucket with `personaId` and `funnelStageId` `-1`. So tag every linked asset too (`taxonomyCategoryIds`, which a PATCH replaces), and leave gaps on purpose when a demo should show missing coverage.
- **Seed the content of unfinished Tasks as drafts** (`"status": {"code": 2}` on the CMS entry, `MANAGE_CMS_GUIDE.md`), so a live page does not show it yet. A draft linked to a Task still counts in the content coverage.

## Reporting Endpoints (`/o/headless-cmp/v1.0`)

| Endpoint | Verified behavior |
| --- | --- |
| `GET /projects/{projectId}/task-statistics` | `{totalCount, inProgressCount, blockedCount, overdueCount}`; `totalCount` reflected new Tasks immediately, with no indexing delay |
| `GET /projects/{projectId}/content-coverage` | `{assetCount, contentCoverageEntries, funnelStages, personas}`; all empty on a Project with no links. With links, see "Personas, Funnel Stages and Content Coverage" |
| `GET /task-statistics`, `GET /projects/{projectId}/user-accounts`, `GET /task-assignees` | Reachable; not exercised beyond the schema |

## Unverified

- **Whether a Task's assignee must be a member of the project space.**
- **How `completionRate` rounds** (3 of 8 gave `37`, which suggests truncation).
- **The Control Panel label and path** ("Campaigns" vs "Projects", inside the CMS product).

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `404` on `/o/c/cmpprojects` | Wrong path | Use `/o/cmp/projects` (read `restContextPath`) |
| `409 Conflict with getObjectEntriesPage` / `postObjectEntry` | Collection called without a scope | Add `/scopes/<scopeId, scopeKey or space ERC>` |
| A Project's Task list is empty | Tasks queried in the wrong space | Use the Project's own `scopeId` or `scopeKey` |
| `assignTo` reads back `{}` | A numeric shape was sent | Send `{"externalReferenceCode": "<user-erc>", "type": "User"}` |
| Linked asset renders blank in CMP | `className` uses an ERC or a DL class | Use the definition's `className` with its generated short code |
| `400` on a missing required field, or `500`, on a Task or link create | A nested relationship object was sent | Send only the flat pointer fields |
| Content coverage puts every asset in the `-1` bucket | The linked assets carry no persona or stage categories | Tag the assets, not only the Project |

## Success Signal

Every planned Task exists under the right Project, with the intended assignee (read back, not `{}`), due date, and state, and `GET /o/headless-cmp/v1.0/projects/{projectId}/task-statistics` returns a `totalCount` equal to the number of Tasks created.
