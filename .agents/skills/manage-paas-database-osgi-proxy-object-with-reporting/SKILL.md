---
name: manage-paas-database-osgi-proxy-object-with-reporting
description: Build read-only reporting dashboards in Liferay backed by an external PostgreSQL database on Liferay Cloud PaaS, using a custom OSGi Cognitive Gateway proxy object, Headless Object APIs, and cooperating dashboard fragments (data tables, ApexCharts, filters, search, PDF/CSV export to Documents & Media). Use when building or debugging PaaS database proxy objects, Cognitive Gateway mappings, or reporting dashboards over external data.
---

# Manage PaaS Database OSGi Proxy Object with Reporting

Read-only reporting dashboards over a PaaS PostgreSQL database: PostgreSQL functions → custom OSGi Cognitive Gateway proxy object → Headless Object API → cooperating dashboard fragments (table, ApexCharts, filters, search, PDF/CSV export to Documents & Media).

Read **[REPORTING_DASHBOARD_ARCHITECTURE.md](references/REPORTING_DASHBOARD_ARCHITECTURE.md)** before building or debugging any layer. Its key traps: drop-then-create PostgreSQL functions to avoid overloads, `indexed: true` on every filterable field, a virtual `search` field because `?search=` is dropped, and parsing OData and sort arrays yourself in the gateway.

## Related Skills

This skill covers the end-to-end reporting pattern. For the individual layers, also use:

- **`liferay-data-apis`**: Object Definition creation and Headless API details.
- **`liferay-ui-fragments`**: Fragment structure, `configuration.json`, and CSS tokens for the dashboard fragments.
- **`liferay-server-cx`**: Microservice-based Proxy Objects (use that skill instead when the backend is a Node/Python microservice rather than a PaaS database with an OSGi gateway).
- **`liferay-admin`**: Deploying the OSGi module and promoting environments on Liferay Cloud PaaS.
- **`liferay-mcp`**: Inspecting the live Object APIs and verifying filters, search, and sorting against a running instance.
