---
name: figma-to-liferay-fragment
description: Generates Liferay DXP Page Fragments (index.html, index.css, configuration.json, fragment.json) or full collections by parsing Figma designs via REST API, Figma URLs, exported JSON, or visual screenshots/mockups. Use when asked to convert Figma designs, frames, page layouts, or screenshots to Liferay DXP fragments.
---

# Figma to Liferay Fragments

Fragment rules (structure, `fragment.json`, scoping, editables, packaging, import errors) are in `.agents/skills/liferay-ui-fragments/references/LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md`. Read it first; this skill adds only the Figma-specific steps.

## 1. Get the Design

- **Figma URL (`/design/`, `/proto/`, `/file/`) — preferred.** Needs `FIGMA_TOKEN` in the environment. Run:

  ```bash
  node .agents/skills/figma-to-liferay-fragment/scripts/fetch_figma.node.js --url "<FIGMA_URL>"
  ```

  It writes `figma_tree_<NODE_ID>.json` (text, hex colors, fonts, node hierarchy) and `figma_snapshot_<NODE_ID>.png` (rendered frame). **Use both:** the JSON for exact copy and CSS values, the PNG for arrangement, overlays, multi-color text spans and responsive decisions.
- **Screenshot** — when there is no token: work from the image alone.
- **Exported JSON** — offline: work from the file alone.

## 2. Split the Design

- One component or frame → one fragment.
- A full page → one fragment per top-level section (header, hero, feature grid, call to action, footer), all in one collection:

```
<collection-name>/
├── collection.json
├── fragments/
│   └── <section-name>/
│       ├── fragment.json      # "type": "component", path keys, thumbnailPath or icon
│       ├── index.html
│       ├── index.css
│       ├── index.js           # only if needed
│       └── configuration.json # only if needed
└── resources/                 # images exported from Figma
```

## 3. Translate

- Auto-layouts and grids → Bootstrap 4 / Clay grid and flex utilities (`row`, `col-*`, `d-flex`, `mb-3`, `btn`).
- Text, images, links and buttons become editables (`data-lfr-editable-id` / `data-lfr-editable-type`; types in `FRAGMENT_LFR_EDITABLE_TYPES.md`). Never the legacy `<lfr-editable>` tag. A heading with inline color spans is `rich-text`.
- Use configuration fields only for real switches (style variant, show/hide), not for content.
- **Fidelity first:** reproduce the layout as designed. Do not add creative extras (overlays, reshaped fields) unless asked.

## 4. Figma-Specific Traps

**Theme tokens.** Never hardcode colors, font stacks or radii. **Ask which theme the site uses.** This skill's `frontend-token-definition.json` describes the **Dialect** theme; read its `cssVariable` / `cssVariableMapping` values instead of guessing names (e.g. `var(--body-bg)`, `var(--color-brand-primary)`, `var(--color-action-primary-default)`, `var(--color-action-primary-hover)`, `var(--color-action-neutral-default)`, `var(--border-radius-xs)`). For **Classic** use `LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md`. For another theme, ask the user to replace `frontend-token-definition.json` with the one from their theme's WAR (e.g. `unzip -p bundles/osgi/portal-war/<theme>.war WEB-INF/frontend-token-definition.json`).

**No CSS `gap` on a Bootstrap `.row`.** Percentage columns (`col-md-4` = 33.333%) plus a gap exceed 100% and the last column wraps. Use the grid's own gutters, and `mb-4 mb-md-0` on columns for stacked mobile spacing.

**No `"dataType": "boolean"` on checkbox fields.** `boolean` is not in the allowed `dataType` enum and the whole collection is rejected on import. Omit `dataType` for checkboxes.

**New versions need new keys.** When producing another iteration (`-v2`, `-v6`), suffix the fragment folder name (its key) and the display name, or the import collides with the previous version.

## 5. Check Before Handing Over

- Every `data-lfr-editable-id` is unique within its fragment, and every link and button has its own `id`.
- `configuration.json` and `fragment.json` parse as JSON.
- Package and import as in the fragment development guide ("Packaging the Collection").
