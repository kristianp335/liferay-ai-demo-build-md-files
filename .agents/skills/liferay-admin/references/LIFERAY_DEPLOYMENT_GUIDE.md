# Deploying to Liferay

What goes where, and how to prove it worked. Always ask the user which runtime they are using (**local Blade/Tomcat**, **LDM Docker**, or **Liferay PaaS**) before running deploy commands. For LDM Docker projects (where runtime/deployment folders live outside the workspace), see the `liferay-docker-manager` skill (`ldm link`, `ldm monitor`, `ldm deploy`). Fragment collections and client extensions are deployed **separately and differently**; never put both in one zip.

| Artifact | Local bundle | Liferay PaaS |
| --- | --- | --- |
| Fragment collection | Zip it (`liferay-ui-fragments/references/LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md` → "Packaging"), then Site Builder → Page Fragments → Import | Same import, on the target environment |
| Frontend client extension (`globalCSS`, `globalJS`, `customElement`, `themeCSS`…) | `blade gw deploy` from the project folder: builds a zip and copies it to `bundles/osgi/client-extensions/` | Deployed as the project **folder** (unzipped) — `liferay-cx-frontend/references/GUIDED_CLIENT_EXTENSION.md` |
| Server-side client extension (microservice) | See `liferay-server-cx/references/LIFERAY_SERVER_CX_GUIDE.md` | Build, then `lcp deploy --extension <name>.zip` (same guide) |
| Site initializer | `blade gw deploy` (creates the site on deploy; `rules/site-initializer-format.md`) | — |
| `portal-ext.properties`, feature flags | `configs/<env>/` then sync to `bundles/` and restart (`FEATURE_FLAGS_GUIDE.md`) | `ENVIRONMENT_PROMOTION_GUIDE.md` |

Do not run `blade gw initBundle` on a local bundle: it deletes and recreates the bundle directory.

## Verify a Deployment

A successful command is not a successful deployment. Check the effect:

- **Fragments:** every fragment appears in the library with its thumbnail, its configuration panel shows the expected fields, and resources load (`[resources:...]`). Import errors: fragment development guide → "When an Import Fails".
- **Client extensions:** the log shows `STARTED <extension-id>`, Applications → Client Extensions lists it, the asset loads at `/o/<extension-id>/<path>`, and page source shows it injected.
- **Pages:** fetch the page and confirm the fragment markup is present; a `200` with an empty content area is the most common silent failure. For public pages, check signed out (`rules/guest-access.md` → "Verify as the Visitor").
- **Liferay PaaS:** tail the service with `lcp log` (`LXC_CLOUD_PROJECT_GUIDE.md`).
