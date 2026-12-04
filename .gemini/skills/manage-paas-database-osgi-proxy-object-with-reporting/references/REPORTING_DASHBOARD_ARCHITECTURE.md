# Reporting Dashboard Architecture (PaaS OSGi Proxy)

This document details the end-to-end architecture for building a dynamic, filterable, sortable, and searchable dashboard using Liferay Objects backed by an external database (PostgreSQL) via a custom OSGi Cognitive Gateway.

---

## 1. Database Layer (PostgreSQL)

To support filtering and searching, the underlying database function must explicitly accept parameters for these operations.

### Key Requirements:
1. **Prevent Overloading:** PostgreSQL overloads functions if the parameter signature changes. Always prepend a `DROP FUNCTION IF EXISTS my_func(TEXT, TEXT);` before `CREATE OR REPLACE FUNCTION` to prevent Liferay's reflection engine from getting confused by multiple versions of the same function.
2. **Filter Parameters:** Create explicit parameters for exact-match dropdown filters (e.g., `p_state TEXT DEFAULT NULL`).
3. **Search Parameter:** Create a parameter for keyword searches (e.g., `p_search TEXT DEFAULT NULL`) and apply it using `ILIKE` across relevant text columns in the `WHERE` clause.

**Example SQL:**
```sql
DROP FUNCTION IF EXISTS my_fn_supply_health(TEXT, TEXT);

CREATE OR REPLACE FUNCTION my_fn_supply_health(
    p_state TEXT DEFAULT NULL,
    p_status TEXT DEFAULT NULL,
    p_search TEXT DEFAULT NULL
)
RETURNS TABLE ( report_id TEXT, plant_name TEXT, current_flow NUMERIC, recorded_at TIMESTAMP )
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY SELECT id, name, flow, recorded_at FROM my_table
    WHERE (p_state IS NULL OR state = p_state)
      AND (p_status IS NULL OR status = p_status)
      AND (p_search IS NULL OR name ILIKE '%' || p_search || '%');
END;
$$;
```

---

## 2. Liferay Object Configuration

Liferay's Headless API has strict rules that will silently drop parameters if the Object Definition is not configured perfectly.

### Key Requirements:
1. **`indexed: true` is Mandatory:** If a field is not indexed, Liferay's Headless framework will reject OData filters (`?filter=myField eq 'value'`) and return 0 results before the OSGi backend even runs. Ensure all filterable fields have `'indexed': True` in the REST payload during provisioning.
2. **Virtual Search Field:** Liferay often drops the native `?search=` parameter for unindexed proxy objects. To bypass this, add a virtual text field to the object named `search` with `'indexed': True`. This allows the frontend to send `?filter=search eq 'keyword'`, ensuring the string securely reaches the OSGi backend.
3. **CGSource Mapping:** The `CGSource` configuration links the Liferay Object fields to the database columns and function parameters.

---

## 3. OSGi Cognitive Gateway (`CognitiveGatewayObjectEntryManager.java`)

Because the storage type is `COGNITIVE_GATEWAY`, Liferay skips its native OData-to-SQL translation. The custom OSGi code must manually parse Headless API parameters into JDBC arguments.

### Key Requirements:
1. **OData Parsing:** The `_readRoutine` must manually parse the `filterString` (e.g., `locationState eq 'TX'`) into a Key/Value map. It must strip Liferay's outer parentheses and single quotes, and securely bind the values to the corresponding PostgreSQL function parameters (`p_state`).
2. **The `searchString` Routing Bug:** Liferay's Headless engine occasionally misroutes raw OData syntax (e.g., `"search eq 'MyKeyword'"`) into the `searchString` parameter instead of `filterString`. The OSGi code must intercept `searchString`, detect the `eq` syntax, strip it, and bind only the raw keyword to the database `p_search` parameter.
3. **Dynamic Sorting (`Sort[]`):** The manager receives a `Sort[]` array from Liferay. It must not hardcode columns. It must iterate over `cgSource.getColumns()`, map the requested Liferay object field to the physical database column name, and dynamically append `ORDER BY "mapped_column" ASC/DESC` to the final SQL string.

---

## 4. Frontend Architecture (Fragments)

The dashboard consists of decoupled fragments (Table, Chart, Filters, Search) that communicate via a global JavaScript Event Bus.

### The Event Bus
All fragments use `window.dashboardFilters = {}` as a central state manager. When a filter changes, a `CustomEvent` named `dashboard-update` is dispatched to the `document`.

### Filter & Search Fragments
- **Dynamic Population:** Filter dropdowns use `Liferay.Util.fetch` with `pageSize=1000` to query the API on load, extract unique values for the target data key, and build their `<option>` lists dynamically.
- **Search Debounce:** Search inputs implement a `setTimeout` debounce (e.g., 400ms) to prevent flooding the server while the user types, combined with instant execution on "Enter" or button click.
- **Broadcasting:** They merge their local state into `window.dashboardFilters`, build a combined OData string (e.g., `locationState eq 'TX' and search eq 'Alpha'`), and dispatch the `dashboard-update` event.

### Data Table Fragment
- **Sorting:** Headers are clickable. The fragment tracks `currentSortColumn` and `currentSortDirection`, renders Liferay Clay up/down arrows (`lexicon-icon-order-arrow`), and appends `?sort=key:dir` to the Headless URL.
- **Semantic Badges:** Client-side JavaScript detects columns containing the word "status" or "state", evaluates the text against Regex, and wraps it in Liferay Clay badges (`label-success`, `label-warning`, `label-danger`).
- **Date Formatting:** ISO 8601 strings are auto-detected via Regex and formatted elegantly using `Intl.DateTimeFormat`.
- **Export to DAM:** 
  - **CSV:** Manually generates a comma-separated blob.
  - **PDF:** Dynamically injects `jsPDF` via CDN, builds an `autoTable`, and outputs a blob.
  - **Upload:** Uses a `FormData` object and `Liferay.Util.fetch` to `POST` the generated blob directly to `/o/headless-delivery/v1.0/document-folders/{folderId}/documents`, saving the export natively into Liferay Documents & Media.
- **API Explorer:** Only visible in Edit Mode. Detect it with `document.body.classList.contains('has-edit-mode-menu')` (or `layoutMode === 'edit'`), the check every other fragment in this pack uses. Allows users to browse Liferay objects, select fields, and use an "Apply All" feature to asynchronously inject generated config strings into Liferay's React-based configuration sidebar (using `doc.execCommand('insertText')` and simulated KeyboardEvents to bypass React state batching).

### Dynamic Chart Fragment (ApexCharts)
- **Aggregation Engine:** Listens to the `dashboard-update` event, fetches the full filtered dataset (`pageSize=1000`), groups by the configured X-Axis, and applies Math (Sum, Average, Count) to the Y-Axis.
- **SVG Rendering:** Uses ApexCharts (loaded safely via CDN) for responsive, enterprise-grade SVG charts. Uses a standardized corporate color palette. 
- **Configuration:** Allows selecting Chart Type (Bar, Line, Donut, Area) directly from the Liferay sidebar.