# External Data (Object Entry Manager)

The Object Entry Manager pattern lets Liferay Objects delegate storage and retrieval to a microservice. Object CRUD calls proxy to the external service; Liferay UI, workflows, and permissions all work transparently.

## Architecture

```
Browser / Portal UI
        │
        ▼
Liferay Object (storageType: ext-Service)
        │  delegates CRUD
        ▼
objectEntryManager CET  ←→  External REST API / DB
```

The CET implements an HTTP server that handles five operations Liferay calls:

| Liferay Call | CET Endpoint |
| --- | --- |
| Create entry | `POST /` |
| Read entry | `GET /<id>` |
| Update entry | `PUT /<id>` |
| Delete entry | `DELETE /<id>` |
| List entries (paged) | `GET /` with `?page=&pageSize=&filter=` |

## Workflow

### Define the Object With `ext-Service` Storage

```bash
curl \
	--data '{
		"label": {"en_US": "<Label>"},
		"name": "<Name>",
		"pluralLabel": {"en_US": "<PluralLabel>"},
		"scope": "company",
		"storageType": "salesforce"
	}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/object-admin/v1.0/object-definitions" \
	--user "test@liferay.com:test"
```

The example above uses `"storageType": "salesforce"` (native Salesforce integration). For the custom CET pattern use `"storageType": "ext-Service"` and continue below.

### Scaffold the `objectEntryManager` CET

The CET is a microservice that Liferay calls inbound, so it is a `microservice` project with an `oAuthApplicationUserAgent` companion (`rules/client-extension-types.md`, `liferay-server-cx`). Required fields per the type card:

```yaml
<workspace-id>-oauth:
  .serviceAddress: localhost:<microservice-port>
  .serviceScheme: http
  name: <Name> OAuth
  scopes:
    - Liferay.Headless.Object.everything
  type: oAuthApplicationUserAgent

<workspace-id>-entry-manager:
  name: <Name> Entry Manager
  oAuth2ApplicationExternalReferenceCode: <workspace-id>-oauth
  objectDefinitionRestContextPath: /o/c/<pluralLabel>
  resourcePath: /<path>
  type: objectEntryManager
```

- `objectDefinitionRestContextPath` must match the published object's REST path exactly.
- In Docker, the service address is usually `host.docker.internal:<port>`.

### Implement the Microservice

The microservice must respond to the five endpoints above. Use any stack (Spring Boot, Node.js, Python). The request and response bodies follow the Liferay Headless delivery envelope:

```json
// GET / — list response

{
  "actions": {},
  "facets": [],
  "items": [{...}],
  "lastPage": 1,
  "page": 1,
  "pageSize": 20,
  "totalCount": 1
}

// POST / — single item response

{
  "id": 123,
  "<fieldName>": "<value>",
  ...
}
```

Liferay authenticates its calls through the companion OAuth entry; check the `Authorization` header on the first call you receive.

### Scopes and Deploy

Minimum scope: `Liferay.Headless.Object.everything`; add `Liferay.Object.Admin.REST.everything` if the entry manager inspects or changes the definition (`liferay-cx-frontend/references/SETUP_OAUTH_GUIDE.md`). Deploy the project, then start the microservice on the port in `.serviceAddress`.

### Verify

```bash
# Create an entry — should proxy to the external system

curl \
	--data '{"<fieldName>": "test"}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/c/<pluralLabel>" \
	--user "test@liferay.com:test"

# List entries — should return data from the external system

curl \
	--silent \
	--url "http://localhost:${PORT}/o/c/<pluralLabel>" \
	--user "test@liferay.com:test"
```

Check the microservice logs to confirm Liferay forwarded the calls. If entries appear empty, the microservice's list response format may not match the expected envelope (see **Implement the Microservice**).

### Troubleshoot

| Symptom | Check |
| --- | --- |
| 500 on entry creation | Microservice unreachable at `.serviceAddress`; check network and port |
| 401 from microservice | Token validation failing in the microservice |
| CET not linked to object | `objectDefinitionRestContextPath` must match exactly; redeploy after fix |
| Empty list from Liferay | Microservice returns nonenvelope JSON; wrap in the Headless page envelope |
