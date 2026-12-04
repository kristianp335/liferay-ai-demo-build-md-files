# Liferay Fragment Development Guide

The single reference for fragment structure, packaging, and the import errors that come from getting them wrong. Configuration field types: `FRAGMENT_LFR_CONFIGURATION_TYPES.md`. Editable types: `FRAGMENT_LFR_EDITABLE_TYPES.md`.

## Collection Structure

```
collection-name/              # Root directory is REQUIRED inside the zip
├── collection.json           # {"name": "...", "description": "..."} — nothing else
├── fragments/
│   └── fragment-name/
│       ├── fragment.json
│       ├── configuration.json   # optional
│       ├── index.html           # FreeMarker template
│       ├── index.css
│       ├── index.js
│       └── thumbnail.png
└── resources/                # Shared assets for every fragment in the collection
    └── image-1.png
```

- A missing `collection.json` causes a `NullPointerException` on import.
- A "flat" zip (no `collection-name/` root) imports once but **fails to overwrite** later, and `resources/` at the bare root is ignored.

## `fragment.json`

```json
{
  "fragmentEntryKey": "my-fragment",
  "name": "My Fragment",
  "type": "component",
  "htmlPath": "index.html",
  "cssPath": "index.css",
  "jsPath": "index.js",
  "configurationPath": "configuration.json",
  "thumbnailPath": "thumbnail.png",
  "icon": "picture"
}
```

- The path keys are `htmlPath`, `cssPath`, `jsPath`, `configurationPath`, `thumbnailPath`. Using `html`/`css` instead gives **"HTML content must not be empty"**.
- `type` is `"component"`. `"section"` works in a manual import but breaks the whole `headless-admin-fragment` set listing (`400 Invalid enum value`) and must not be used in a site initializer.
- Every fragment needs a `thumbnail.png` with `thumbnailPath`, **or** an `icon` (e.g. `picture`, `users`, `page-header`). Without either, a later overwrite of the collection is silently rejected.
- Form input fragments use `"type": "input"` (`LIFERAY_FORM_FRAGMENT_GUIDE.md`).

## `configuration.json`

Fields must be nested in a `fieldSets` array; a top-level `fields` gives **"required key [fieldSets] not found"**.

```json
{
  "fieldSets": [
    {
      "fields": [
        {"name": "title", "label": "Title", "type": "text", "defaultValue": "Hello"}
      ]
    }
  ]
}
```

- **`image`, `link` and `rich-text` are not configuration types** ("is not a valid enum value"). Make those elements editable in the HTML instead.
- `select` options go in `typeOptions.validValues` (an object holding an array). A bare array gives **"expected type: JSONObject, found: JSONArray"**; `options` is deprecated.
- A `url` field needs a non-empty, absolute `defaultValue` (`"#"` or a full URL). An empty or relative one can throw a `NullPointerException` in `_getURLValue` on import.
- Do not duplicate an editable element's content (text, link, image) as a configuration field. Use configuration for behavior and layout switches only.

## FreeMarker in `index.html`

Every configuration value needs a default, or the template fails with **"The following has evaluated to null or missing"**:

```html
<h2>${configuration.title!'My Default Title'}</h2>

[#if (configuration.showFeature)!false]
    <div>Feature</div>
[/#if]
```

Useful variables: `fragmentEntryLinkNamespace` (prefix element IDs so two copies of a fragment on one page do not collide), `themeDisplay`, `locale`.

## Editable Content and IDs

- Make content editable with `data-lfr-editable-id` + `data-lfr-editable-type`, with the default content in `index.html`.
- **Every `<a>` and interactive button needs a unique, stable `id` attribute.** Liferay's A/B testing, conversion goals and click tracking identify targets by it, and fail silently without it.

```html
<a id="acme-hero-primary-cta" class="btn btn-primary" data-lfr-editable-id="cta-link" data-lfr-editable-type="link" href="#">Explore</a>
```

- Drop zones: the tag is `<lfr-drop-zone>` (not `lfr-dropzone`), and each one needs a unique `data-lfr-drop-zone-id` (not `id`): `<lfr-drop-zone data-lfr-drop-zone-id="mega-menu-1"></lfr-drop-zone>`. Make empty drop zones visible in edit mode (dashed border) so authors can find them.

## CSS

**Scoping:** add a wrapper `div` with a unique class at the root of `index.html`, and prefix every rule with `#wrapper` plus that class:

```css
#wrapper .acme-hero .acme-hero__title { ... }
```

The one deliberate exception is site wide heading rules in the master page's header fragment (`THEME_AND_DESIGN_GUIDE.md`).

**Tokens:** map fragment colors to the Classic theme tokens (`var(--primary)`, `var(--body-color)`, …) so the style book controls the brand. Handle spacing and layout yourself. Token list: `LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md`.

**Icons and fonts:** prefer inline SVG icons (no icon font requests). Load common web fonts with `@import`; host only custom brand fonts locally, and delete unused font files.

## Resources

- Put images and SVGs in the collection's `resources/` folder and reference them as `[resources:filename.ext]`.
- Never use relative paths (`../../resources/x.png`); they break after import.
- Generate placeholder images and `thumbnail.png` files with the `generate-images` skill.

```html
<img src="[resources:hero.jpg]" alt="Descriptive alt text" data-lfr-editable-id="hero-image" data-lfr-editable-type="image">
```

## JavaScript

- Liferay provides `fragmentElement` (the fragment's root element), `configuration` (the configuration values) and `layoutMode` (`'edit'` in the Page Editor) to `index.js`.
- Query inside `fragmentElement`, not `document`, so copies of the fragment stay independent.
- Call Headless APIs with `Liferay.Util.fetch` (it handles the session and CSRF token) or pass `Liferay.authToken` as `p_auth`.
- Commerce storefronts: the current account is `Liferay.CommerceContext.account.accountId` (check that `Liferay.CommerceContext.account` exists first).

## Edit Mode

Liferay adds the class `has-edit-mode-menu` to `<body>` in the Page Editor. Use it to keep content editable:

- Show content hidden by scroll animations (`opacity: 0`, transforms) and stop animations.
- Force open mega menus, drawers and hidden drop zones so authors can drop widgets into them.
- Undo `position: absolute`/`fixed` and `z-index` that overlap the editor toolbars.

```css
body.has-edit-mode-menu .acme-hero .fade-in { opacity: 1 !important; transform: none !important; transition: none !important; }
```

In JavaScript, skip carousels, maps and data fetching in edit mode:

```javascript
if (layoutMode === 'edit' || document.body.classList.contains('has-edit-mode-menu')) {
    return;
}
```

## Reusing the Bundled Header

`.gemini/ef-header/` is a complete header fragment (Everflow) to copy and rebrand:

- Navigation from a Liferay navigation menu over Headless Delivery, with a fallback to the site's pages.
- Five mega menu drop zones (`mega-menu-1`…`5`) kept in sync by a `MutationObserver`, plus drop zones for the language selector, account selector and commerce cart.
- Mobile hamburger menu (breakpoint 768px), search and login modals, edit mode handling.
- Configuration: `showSearch`, `showUserMenu`, `navigationMenuId`, `sitePrefix`, `headerStyle`.

To reuse it: copy it into your collection, find-and-replace the `ef-` class prefix and the "Everflow" text, map its CSS variables to the theme tokens, and replace the logo. Its `fragment.json` uses `"type": "section"`; change that to `"component"` for a site initializer.

## Packaging the Collection

Liferay's importer is strict about zip structure. Standard OS tools (`Compress-Archive`, `tar`) produce archives it silently rejects. Always package with the bundled script:

```bash
python .gemini/skills/liferay-ui-fragments/scripts/package_fragment_collection.py [fragments-dir]
```

`fragments-dir` (default `./fragments`) holds one folder per collection, each with a `collection.json`. The script writes `<fragments-dir>/build/<collection>.zip`, with every entry under the collection folder name, and skips hidden files and folders.

Import the zip at **Site Builder → Page Fragments → Import**. Deploying client extensions is separate: never zip a client extension and a fragment collection together (`liferay-admin/references/LIFERAY_DEPLOYMENT_GUIDE.md`).

## When an Import Fails

| Symptom | Cause |
| --- | --- |
| "HTML content must not be empty" | `fragment.json` uses `html`/`css` instead of `htmlPath`/`cssPath` |
| "required key [fieldSets] not found" | `fields` not wrapped in `fieldSets` |
| "is not a valid enum value" | `image`, `link` or `rich-text` used as a configuration type |
| "expected type: JSONObject, found: JSONArray" | `select` options not in `typeOptions.validValues` |
| "evaluated to null or missing" | a `${configuration.x}` without a `!` default |
| `NullPointerException` in the configuration parser | missing `collection.json`, or an empty/relative `url` default |
| First import works, re-import does not overwrite | flat zip, or a fragment without both `thumbnailPath` and `icon` |
| Images missing after import | resources not in `resources/`, or not referenced as `[resources:...]` |
