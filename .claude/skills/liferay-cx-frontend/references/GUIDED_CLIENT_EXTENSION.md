# Client Extension Basics

Type names and required fields: `rules/client-extension-types.md`. Which types may share one project: same card → "Which Types May Share a Project".

## Where They Live

- Each client extension project is a folder under the workspace's `client-extensions/` directory. No `build.gradle` is needed; the workspace plugin detects them.
- Start from Liferay's samples rather than memory: <https://github.com/liferay/liferay-portal/tree/master/workspaces/liferay-sample-workspace/client-extensions> (e.g. `liferay-sample-custom-element-1`). Copy a sample's `client-extension.yaml` structure exactly, then change names.

## `client-extension.yaml`

Each extension is its **own top-level key**; `assemble` is a top-level block that copies built files into `static/`, and URLs are relative to that:

```yaml
assemble:
  - from: assets
    into: static

acme-main-css:
  name: "Acme Main CSS"
  type: globalCSS
  url: "css/main.css"

acme-global-js:
  name: "Acme Global JS"
  type: globalJS
  url: "js/global.js"
  async: true
  data-senna-track: permanent
  fetchpriority: low
```

Do **not**:

- put `assemble` inside an extension entry — it is always a top-level block;
- group extensions under a single `client-extension:` key, or add file-level `id`/`name` keys;
- list several files under one `urls` entry of a `globalCSS`/`globalJS` — **one file per extension**.

An OAuth entry is referenced by its **top-level key**, not its `name` (`SETUP_OAUTH_GUIDE.md`).

## Build and Deploy

**Local bundle:** from the project folder run `blade gw deploy`. It builds a `.zip` into the project's `dist/` and copies it to `bundles/osgi/client-extensions/`. The log then shows `STARTED <extension-id>`.

**Liferay PaaS:** frontend client extensions are deployed as the project **folder** (unzipped), not as a zip. Server-side (microservice) extensions are the exception: they are built to a zip and deployed with `lcp deploy --extension` (`liferay-server-cx/references/LIFERAY_SERVER_CX_GUIDE.md`).

<!-- TODO(Liferay SE): add the exact PaaS steps for frontend client extensions (where the folder goes, how it is picked up). -->

Never zip a client extension and a fragment collection together.

## Verify

1. The log shows `STARTED <extension-id>`, and Applications → Client Extensions lists it.
1. The asset loads at its direct URL (`/o/<extension-id>/css/main.css`).
1. Page source: `globalCSS`/`globalJS` are injected into `<head>`.
1. A `customElement` appears in the Page Editor under **Fragments and Widgets → Widgets → Client Extensions**; drag it onto a page and publish.
