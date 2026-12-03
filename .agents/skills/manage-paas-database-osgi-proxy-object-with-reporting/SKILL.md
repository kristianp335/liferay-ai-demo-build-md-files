---
name: manage-paas-database-osgi-proxy-object-with-reporting
description: Build read-only reporting dashboards in Liferay backed by an external PostgreSQL database on Liferay Cloud PaaS, using a custom OSGi Cognitive Gateway proxy object, Headless Object APIs, and cooperating dashboard fragments (data tables, ApexCharts, filters, search, PDF/CSV export to Documents & Media). Use when building or debugging PaaS database proxy objects, Cognitive Gateway mappings, or reporting dashboards over external data.
---

# Manage PaaS Database OSGi Proxy Object with Reporting

This skill provides expert procedural knowledge for creating high-performance, read-only reporting dashboards in Liferay. It covers the full stack: from PostgreSQL database functions, through a custom OSGi Cognitive Gateway mapping, up to headless REST APIs, and finally into interactive, cross-communicating frontend fragments (Data Tables, ApexCharts, Filters, Searches, and Exports).

## Core Workflows

- **Database Functions:** Creating PostgreSQL functions that support dynamic OData filtering, keyword searching, and avoid function overloading conflicts.
- **Cognitive Gateway OSGi:** Intercepting Liferay's Object API requests to manually parse OData strings, correct misrouted search parameters, and dynamically append `ORDER BY` sorting clauses based on mapping schemas.
- **Headless Object Provisioning:** Configuring Liferay Custom Objects with `indexed: true` and virtual search fields to bypass strict Headless API parameter dropping.
- **Frontend Dashboard Fragments:** Building complex, cooperating UI fragments that share state via JavaScript CustomEvents, including Data Tables with DAM exports (PDF/CSV) and dynamic ApexCharts.

## STRICT EXECUTION PROTOCOL (MANDATORY READS)

You MUST NOT rely on pre-existing knowledge of Liferay proxy objects or OSGi storage. You MUST use the `read_file` tool to read the following documents BEFORE attempting to build or debug reporting proxy objects:

- **[REPORTING_DASHBOARD_ARCHITECTURE.md](references/REPORTING_DASHBOARD_ARCHITECTURE.md)**: The definitive guide on how all layers (DB, OSGi, Liferay Objects, and Fragments) interact to provide filtering, searching, sorting, and charting.
- **`.agents/skills/liferay-shared/references/LIFERAY_BEST_PRACTICES.md`**: The shared Liferay best practices that apply to every skill.

## Related Skills

This skill covers the end-to-end reporting pattern. For the individual layers, also use:

- **`liferay-data-apis`**: Object Definition creation and Headless API details.
- **`liferay-ui-fragments`**: Fragment structure, `configuration.json`, and CSS tokens for the dashboard fragments.
- **`liferay-server-cx`**: Microservice-based Proxy Objects (use that skill instead when the backend is a Node/Python microservice rather than a PaaS database with an OSGi gateway).
- **`liferay-admin`**: Deploying the OSGi module and promoting environments on Liferay Cloud PaaS.
- **`liferay-mcp`**: Inspecting the live Object APIs and verifying filters, search, and sorting against a running instance.
