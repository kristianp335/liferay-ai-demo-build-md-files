---
name: liferay-cx-frontend
description: Expert guidance for packaging and deploying Liferay Client Extensions (React, JS, CSS). Focuses on frontend-driven extensions and OAuth2 client integration.
---

# Liferay CX Frontend

Always read **[GUIDED_CLIENT_EXTENSION.md](references/GUIDED_CLIENT_EXTENSION.md)** before writing a `client-extension.yaml`: project location, YAML rules, local vs PaaS deployment, verification.

> **Mandatory Style Book Rule:** Consume Liferay Classic Style Book CSS tokens (`var(--primary)`, `var(--secondary)`, `var(--btn-primary-background-color)`, etc. — see `liferay-ui-fragments/references/LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md`) for brand colors instead of hardcoding hex values. When using Tailwind/shadcn, **remove or rename** shadcn's `:root` `--primary` / `--secondary` HSL triplet variables so they never shadow Liferay's hex Style Book tokens.

Then read only what the task needs:

| Task | Read |
| --- | --- |
| A React custom element widget | [REACT_CUSTOM_ELEMENT_CLIENT_EXTENSION_GUIDE.md](references/REACT_CUSTOM_ELEMENT_CLIENT_EXTENSION_GUIDE.md) |
| OAuth entries, or browser code calling a client extension | [SETUP_OAUTH_GUIDE.md](references/SETUP_OAUTH_GUIDE.md) |
| Tracking custom events with the Analytics SDK | `liferay-admin/references/MANAGE_ANALYTICS_GUIDE.md` |
| `type` values and required fields | `liferay-shared/rules/client-extension-types.md` |
| themeCSS / globalCSS for branding | `liferay-ui-fragments/references/THEME_AND_DESIGN_GUIDE.md` |
