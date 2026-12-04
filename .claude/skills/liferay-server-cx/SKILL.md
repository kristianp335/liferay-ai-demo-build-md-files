---
name: liferay-server-cx
description: Expert guidance for creating server-side Liferay Client Extensions (Object Actions, Workflow Actions, and Proxy Objects) as microservices and deploying them on Liferay Cloud PaaS.
---

# Liferay Server-Side Client Extensions

Read **[LIFERAY_SERVER_CX_GUIDE.md](references/LIFERAY_SERVER_CX_GUIDE.md)** before writing code: the `client-extension.yaml`, `LCP.json` and `application.json` shapes, the payload format, credential injection, and the Liferay Cloud deploy sequence.

Related facts:

- Action triggers, executors and payload shape: `liferay-shared/rules/object-actions-catalog.md`.
- Type names, required fields and project grouping: `liferay-shared/rules/client-extension-types.md`. Scopes: `liferay-shared/rules/oauth-scopes.md`.
- Objects backed by an external service (`objectEntryManager`): `liferay-data-apis/references/EXTERNAL_DATA_INTEGRATION_GUIDE.md`.
- Read-only reporting over a PaaS PostgreSQL database through an OSGi gateway: use `manage-paas-database-osgi-proxy-object-with-reporting` instead.

**Default to Node.js with Express** for demo microservices (small containers, fast start, native JSON). Use Spring Boot only when the demo needs an enterprise Java story.
