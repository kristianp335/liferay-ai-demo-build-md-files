# Fragment Configuration Types (`configuration.json`)

`image`, `link` and `rich-text` are **not** valid here; make those elements editable in `index.html` (`FRAGMENT_LFR_EDITABLE_TYPES.md`). Fields sit inside `fieldSets[].fields`; a field set may carry a `label` to group fields in the sidebar. Optional on any field: `dataType` (e.g. `"string"`), `description`, `defaultValue`. **Never set `"dataType": "boolean"`** (on checkboxes or anywhere): it is not an allowed value and the whole collection is rejected on import.

Read values in FreeMarker as `${configuration.<name>!'default'}` and in `index.js` as `configuration.<name>`.

| `type` | Holds | Example field |
| --- | --- | --- |
| `text` | Single-line string | `{"name": "heading", "label": "Heading", "type": "text", "defaultValue": "Welcome"}` |
| `select` | One of a fixed list | see below |
| `checkbox` | Boolean | `{"name": "showImage", "label": "Show Image", "type": "checkbox", "defaultValue": true}` |
| `colorPicker` | Any color | `{"name": "bg", "label": "Background", "type": "colorPicker", "defaultValue": "#FFFFFF"}` |
| `colorPalette` | Color from a fixed palette | `{"name": "brand", "label": "Brand Color", "type": "colorPalette", "typeOptions": {"colors": ["#00A5B8", "#002D3A"]}}` |
| `length` | CSS length (`px`, `%`, `rem`, `var(...)`) | `{"name": "gap", "label": "Gap", "type": "length", "defaultValue": "var(--spacer-2, .5rem)"}` |
| `url` | URL | `{"name": "linkUrl", "label": "Link URL", "type": "url", "defaultValue": "https://www.liferay.com"}` — default must be non-empty and absolute |
| `itemSelector` | A portal item (web content, document, category…) | `{"name": "article", "label": "Article", "type": "itemSelector", "typeOptions": {"itemType": "com.liferay.journal.model.JournalArticle"}}` |
| `collectionSelector` | A collection of items | `{"name": "items", "label": "Items", "type": "collectionSelector"}` |
| `navigationMenuSelector` | A navigation menu | `{"name": "menu", "label": "Menu", "type": "navigationMenuSelector"}` |
| `videoSelector` | A video from Documents and Media | `{"name": "video", "label": "Video", "type": "videoSelector"}` — see below |

## `select`

Options are an **object** holding `validValues`; a bare array fails import with "expected type: JSONObject, found: JSONArray".

```json
{
  "name": "textAlign",
  "label": "Text Alignment",
  "type": "select",
  "defaultValue": "left",
  "typeOptions": {
    "validValues": [
      {"value": "left", "label": "Left"},
      {"value": "center", "label": "Center"}
    ]
  }
}
```

## `videoSelector`

The value is a **JSON string**, not a URL. Its `html` property holds the `<iframe>` or `<video>` markup. Read it from `configuration` in `index.js` (passing it through a `data-` attribute breaks rendering), parse it, and inject the markup:

```javascript
let videoData;

try {
    videoData = JSON.parse(configuration.video);
} catch (e) {
    return;
}

if (videoData && videoData.html) {
    const container = fragmentElement.querySelector('.my-video-container');

    container.innerHTML = videoData.html;

    // Wait for the injected element before changing it (autoplay, controls, URL params)
    requestAnimationFrame(() => {
        const media = container.querySelector('iframe, video');
        // ...
    });
}
```
