---
name: liferay-admin
description: Procedural knowledge for Liferay workspace setup, deployments, Liferay Cloud (lcp CLI), environment promotion (Dev/UAT/Prod), feature flags, Glowroot APM, Lighthouse performance optimisation and Analytics (LDP) connection.
---

# Liferay Administration

Read the reference for the task before running commands:

| Task | Read |
| --- | --- |
| New workspace, starting the server, workspace conventions | [INITIAL_SETUP_GUIDE.md](references/INITIAL_SETUP_GUIDE.md) |
| Deploying fragments or client extensions (local and PaaS), verifying a deploy | [LIFERAY_DEPLOYMENT_GUIDE.md](references/LIFERAY_DEPLOYMENT_GUIDE.md) |
| Liferay Cloud with the `lcp` CLI | [LXC_CLOUD_PROJECT_GUIDE.md](references/LXC_CLOUD_PROJECT_GUIDE.md) |
| Environment configs, promotion, exporting objects, capturing a site | [ENVIRONMENT_PROMOTION_GUIDE.md](references/ENVIRONMENT_PROMOTION_GUIDE.md) |
| Enabling feature flags, or a Headless call failing with 404 / 400 `UnsupportedOperationException` | [FEATURE_FLAGS_GUIDE.md](references/FEATURE_FLAGS_GUIDE.md) |
| Lighthouse / Web Vitals scores | [LIFERAY_PERFORMANCE_OPTIMISATION_GUIDE.md](references/LIFERAY_PERFORMANCE_OPTIMISATION_GUIDE.md) |
| Server-side slowness (SQL, JVM, caches) with Glowroot | [GLOWROOT_PERFORMANCE_GUIDE.md](references/GLOWROOT_PERFORMANCE_GUIDE.md) |
| Connecting Analytics Cloud / LDP, tracking events | [MANAGE_ANALYTICS_GUIDE.md](references/MANAGE_ANALYTICS_GUIDE.md) |
| Connecting AI Hub | the `liferay-ai-hub` skill |
| Running Liferay locally with Docker (`ldm` — optional alternative to Blade/Tomcat or PaaS) | the `liferay-docker-manager` skill |

Always ask the user which runtime they are using (local Blade/Tomcat, LDM Docker, or Liferay PaaS) before running deploy or server commands. Ask before restarting Tomcat/Docker or changing `portal-ext.properties`.
