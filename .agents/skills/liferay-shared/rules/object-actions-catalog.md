# Object Actions Catalog

Covers object action triggers, conditions, and executor types. For CET-backed actions the procedure is `liferay-server-cx/references/LIFERAY_SERVER_CX_GUIDE.md`.

## Triggers

Triggers fire automatically based on the lifecycle of an object entry. A `standalone` action fires only when invoked explicitly.

| Trigger Key | When It Fires | Typical Use |
| --- | --- | --- |
| `onAfterAdd` | After an entry is created and committed | Welcome notification, audit log entry |
| `onAfterUpdate` | After an entry is updated and committed | Change notification, recalculation |
| `onAfterDelete` | After an entry is deleted | Cascade cleanup, audit log |
| `standalone` | On demand via the Actions menu or API | Manual approval step, data export |

## Condition Expressions

A condition expression limits when the action runs. Leave the `conditionExpression` field empty to run on every trigger event.

Expression syntax mirrors object validation expressions. Use field references and comparison operators:

```
status == "approved"
amount > 1000
(priority == "high") AND (assigneeId != null)
```

Consult learn.liferay.com for the full expression builder reference (search `object validations expression builder`).

## Action Executor Types

### `notification`

Sends an in app or email notification using a notification template.

Required `parameters`:

```json
{
	"notificationTemplateId": "<template-id>"
}
```

Create the template first via `POST /o/notification/v1.0/notification-templates`. Template body supports field interpolation with `[%OBJECT_FIELD_NAME%]` tokens.

### `add-object-entry`

Creates a new entry in the target object definition.

Required `parameters`:

```json
{
	"objectDefinitionId": "<target-definition-id>",
	"predefinedValues": [
		{
			"name": "<fieldName>",
			"value": "<value>"
		}
	]
}
```

### `update-object-entry`

Updates an existing entry in the same or another object definition.

Required `parameters`:

```json
{
	"objectDefinitionId": "<target-definition-id>",
	"objectEntryId": "<expression-resolving-to-id>",
	"predefinedValues": [
		{
			"name": "<fieldName>",
			"value": "<new-value>"
		}
	]
}
```

### `webhook`

POSTs a JSON payload to an external URL.

Required `parameters`:

```json
{
	"secret": "<hmac-secret>",
	"url": "<https://endpoint.example.com/hook>"
}
```

Liferay signs each request with `HMAC-SHA256` using the secret. The `X-Liferay-Webhook-Signature` header carries the hex digest.

### `groovy`

Executes a Groovy script on the portal JVM.

Required `parameters`:

```json
{
	"script": "<groovy source>"
}
```

**Availability: self hosted is necessary but not sufficient.** Beyond the SaaS exclusion, creating a `groovy` action is gated at runtime by `ScriptManagementConfiguration.isAllowScriptContentToBeExecutedOrIncluded()`, which is **off by default on current DXP**. With it off the definition is rejected outright:

```text
400 ObjectActionExecutorKeyException
Groovy script based object actions are not allowed
```

Verified on a self hosted 2026.Q2 bundle. Treat Groovy as unavailable until proven otherwise: probe by creating a throwaway action before designing a solution around one, because turning the flag on is a portal wide decision to permit arbitrary script execution — surface it to the user rather than enabling it silently. Prefer a scriptless alternative where one exists (an `Aggregation` field replaces a hand maintained counter — see `rules/guest-access.md`). Source: `ObjectActionLocalServiceImpl`.

**Script bindings are the entry's fields as top level variables — there is no `objectEntry` object.** `GroovyObjectActionExecutorImpl` passes `ObjectEntryVariablesUtil.getVariables(...).get("baseModel")` as the binding, which spreads `objectEntry.values` directly. So a `Registration` field is referenced as bare `attendeeName`, and a relationship foreign key as bare `r_eventRegistrations_c_eventId`.

Also bound: `creator`, `currentDate`, `currentUserId`, `currentUserExternalReferenceCode`, `groupId`, `id` (the entry ID), and `entryDTO`. Guard optional fields with `binding.hasVariable("<name>")` — referencing an absent one throws `MissingPropertyException`. Source: `ObjectEntryVariablesUtil`.

### `objectAction` (Client Extension)

Calls a deployed `objectAction` CET microservice.

Required `parameters`:

```json
{
	"clientExtensionEntryExternalReferenceCode": "<cet-erc>",
	"objectActionExecutorKey": "objectAction"
}
```

The microservice receives a POST with the object entry payload and a Bearer token. Implement it as an `objectAction` CET (`liferay-server-cx`).

## REST Payload Shape

Object action definition body:

```json
{
	"active": true,
	"conditionExpression": "<expression or empty string>",
	"description": "<optional description>",
	"label": {"en_US": "<Display Label>"},
	"name": "<camelCaseName>",
	"objectActionExecutorKey": "<executor-type>",
	"objectActionTriggerKey": "<trigger>",
	"parameters": { ... }
}
```

## References

- `rules/client-extension-types.md` — the `objectAction` CET type.
- `rules/oauth-scopes.md` — scopes for CET backed actions.
- Objects: `https://learn.liferay.com/w/dxp/low-code/objects`