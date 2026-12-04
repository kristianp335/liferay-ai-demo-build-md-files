# Editable Types (`data-lfr-editable-type`)

Each editable element needs a `data-lfr-editable-id` (unique within the fragment) and a `data-lfr-editable-type`. Put the default content in `index.html`, and do **not** add a matching field to `configuration.json`.

| Type | Tag | Editor gets |
| --- | --- | --- |
| `text` | Any text tag (`h1`, `p`, `span`…) | Plain text editing |
| `rich-text` | Block element (`div`, or a heading with inline `<span>`s) | WYSIWYG editor |
| `html` | Block element (`div`) | Raw HTML |
| `image` | `<img>` | Image picker (Documents and Media) |
| `link` | `<a>` | URL, target and link text |
| `date-time` | `<time>`, `<span>` | Date picker |
| `action` | `<button>` | An object action to trigger |

```html
<h1 data-lfr-editable-id="headline" data-lfr-editable-type="text">Default headline</h1>

<div data-lfr-editable-id="body" data-lfr-editable-type="rich-text">
  <p>Default <b>rich</b> text.</p>
</div>

<img src="[resources:default-image.png]" alt="Default image" data-lfr-editable-id="hero-image" data-lfr-editable-type="image">

<a id="hero-cta" href="/default-link" data-lfr-editable-id="hero-cta-link" data-lfr-editable-type="link">Default link text</a>

<time datetime="2025-12-16" data-lfr-editable-id="event-date" data-lfr-editable-type="date-time">December 16, 2025</time>

<button id="report-download" data-lfr-editable-id="download" data-lfr-editable-type="action">Download Report</button>
```

Links and buttons also need their own `id` attribute for A/B testing and click tracking (`LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md`).

A placement in a page definition can override an editable with a literal; that replaces the element's **inner markup**, so CSS that targets a nested tag inside it stops matching (`THEME_AND_DESIGN_GUIDE.md`).

## Drop Zones

`<lfr-drop-zone>` is not an editable type but a tag that lets authors drop fragments or widgets inside your fragment. Give each one a unique `data-lfr-drop-zone-id` (not `id`):

```html
<div class="my-container">
  <lfr-drop-zone data-lfr-drop-zone-id="main-zone"></lfr-drop-zone>
</div>
```
