# CMS: Spaces, Structures, Entries, Documents

The CMS product is an editorial layer **on top of Objects**, not a separate engine:

| CMS term | Underlying primitive |
| --- | --- |
| Space | An Asset Library (a "depot"), `type: "Space"` |
| Content Structure | An Object Definition with `"scope": "depot"` |
| Content Entry | An Object Entry, scoped to the Space's own group |
| Folder (the CMS left-hand tree) | An Object Entry Folder, via `headless-object` |

Everything below was verified live on 2026.q3.2 (2026-09-29) unless marked otherwise. The CMS module needs no feature flag from 2026.Q3; on 2026.Q1 and 2026.Q2 its APIs need `LPD-17564` (`liferay-admin/references/FEATURE_FLAGS_GUIDE.md`). Sections marked *2026.Q4* were verified by writing a Space, five structures (two with repeatable groups), files and entries on a local 2026.Q4.0 bundle (2026-11-18).

## Modeling Decision

The choice is authorial intent, not capability — both are Object Definitions:

| Need | Use |
| --- | --- |
| Authored and revised over time, needs draft, versioning, scheduling, reuse across pages | CMS Content Structure (this guide) |
| One record per event or transaction, created by a system or a form | Plain object (`OBJECT_DEFINITION_CREATION_AND_POPULATION.md`) |
| Transactional records that point at editorial content | A plain object with a normal relationship to the CMS structure |

Quick test: if an author would open it in an editor, leave mid-edit, and publish later, it is CMS content.

## Well-Known ERCs

| ERC | What it is |
| --- | --- |
| `L_CMS_CONTENT_STRUCTURES` | Object folder for authored structures. Built-ins in it: `L_CMS_BASIC_WEB_CONTENT`, `L_CMS_BLOG` |
| `L_CMS_FILE_TYPES` | Object folder for file-backed structures. Built-ins in it: `L_CMS_BASIC_DOCUMENT`, `L_CMS_EXTERNAL_VIDEO` |
| `L_CMS_STRUCTURE_REPEATABLE_GROUPS` | Object folder for repeatable groups (see "Repeatable Groups" below). Empty until you add one |
| `L_CMS_CONTENT_SETTINGS` | System object folder of the CMS |
| `L_CMP_PROJECT_MANAGEMENT_DEFINITIONS` | Object folder of the CMP definitions (`MANAGE_CMP_CAMPAIGNS_GUIDE.md`) |
| `L_CMS` | ERC of the internal **CMS site**, which holds the vocabularies the CMS uses (step 7) |
| `L_CONTENTS`, `L_FILES` | The two root **entry** folders of every Space (the "Contents" and "Files" sections) |

## Workflow

### 1. Create the Space

```bash
curl \
	--data '{
		"externalReferenceCode": "<space-erc>",
		"name": "<Space Name>",
		"type": "Space"
	}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/headless-asset-library/v1.0/asset-libraries" \
	--user "test@liferay.com:test"
```

- **Read `siteId` from the response and keep it.** It is the Space's scope id for entries and folders. It differs from `id` (+1 in every run observed, but read it, never derive it).
- **The ERC works in paths** (`/asset-libraries/<space-erc>`).
- **A repeated POST with the same ERC returns `400 "This external reference code is already in use."`** — it is not an upsert. The list filter `type eq 'Space'` works; a filter on `externalReferenceCode` returns `400 InvalidFilterException`.
- **`PUT /asset-libraries/<erc>` creates a missing Space or classic library** with that ERC and the body's `type` (`Space`, `AssetLibrary`). **But never PUT an existing one.** Without `settings` the repeat PUT is a `500` (NPE at `AssetLibraryResourceImpl:374`: the update path merges `_putUnicodeProperties(null)`). With `"settings": {}` it answers `200` and **rewrites every setting from defaults**, so `useCustomLanguages` flips from `true` to `false`. So a script GETs by ERC, PUTs only on a `404`, and leaves an existing one alone. Verified on 2026.q3.5.
- **Asset library `type` values** seen on 2026.Q3.1: `Space` (CMS), `AssetLibrary` (classic), `Project` (one per CMP project) and `DesignLibrary`. The default `AssetLibrary` is not a CMS Space.
- **`settings` is optional.** Defaults are returned (`logoColor: "outline-0"`, `trashEnabled`, `sharingEnabled`, …), and `logoColor` values such as `outline-3` round trip.

### 2. Connect the Space to Each Site That Renders Its Content

**This is the step that makes content appear.** A Collection Display bound to a depot-scoped structure renders **nothing** — for an admin too — until the Space is connected to the page's Site:

```bash
curl \
	--data '{"searchable": true}' \
	--header "Content-Type: application/json" \
	--request PUT \
	--silent \
	--url "http://localhost:${PORT}/o/headless-asset-library/v1.0/asset-libraries/<space-erc>/connected-sites/<site-erc>" \
	--user "test@liferay.com:test"
```

- **Detection:** the collection block is simply absent (no "No Results Found" text on 2026.q3.2). Each render logs `Unable to get object entries for object definition <id>`, caused by `com.liferay.account.exception.NoSuchGroupException`, from `DefaultObjectEntryManagerImpl.getObjectEntries`. Check `GET .../asset-libraries/<space-erc>/connected-sites` before suspecting permissions: an admin seeing nothing is not a permission problem.
- **`searchable` accepts `true` or `"true"`** and reads back as a boolean.
- **Deleting the Site deletes the connection.** A reprovision (delete the site, redeploy the initializer) therefore leaves the Space unconnected: repeat the PUT after every reprovision.
- **A Site can be connected to several Spaces.** A Space connected to several Sites was not tested.

### 3. Create the Content Structure

The same `POST /o/object-admin/v1.0/object-definitions` as any object, with `"scope": "depot"`, the CMS object folder, the Space it accepts, and the fields inline:

```json
{
	"enableComments": true,
	"enableFriendlyURLCustomization": true,
	"enableIndexSearch": true,
	"enableLocalization": true,
	"enableObjectEntryDraft": true,
	"enableObjectEntryHistory": true,
	"enableObjectEntrySchedule": true,
	"enableObjectEntryVersioning": true,
	"externalReferenceCode": "<STRUCTURE_ERC>",
	"label": {"en_US": "<Label>"},
	"name": "<Name>",
	"objectDefinitionSettings": [
		{"name": "acceptedGroupExternalReferenceCodes", "value": "<space-erc>"}
	],
	"objectFields": [
		{"DBType": "String", "businessType": "Text", "externalReferenceCode": "<STRUCTURE_ERC>_TITLE", "indexed": true, "label": {"en_US": "Title"}, "localized": true, "name": "title", "required": true, "system": true},
		{"DBType": "Clob", "businessType": "RichText", "externalReferenceCode": "<STRUCTURE_ERC>_SUMMARY", "indexed": true, "label": {"en_US": "Summary"}, "localized": true, "name": "summary", "required": false}
	],
	"objectFolderExternalReferenceCode": "L_CMS_CONTENT_STRUCTURES",
	"pluralLabel": {"en_US": "<Plural Label>"},
	"scope": "depot",
	"status": {"code": 0},
	"titleObjectFieldName": "title"
}
```

- **`status: {"code": 0}` in the body publishes it at once** (`approved`, no publish call).
- **`restContextPath` is `/o/c/<name lowercased + "es">`** (`ZzTestNews` → `/o/c/zztestnewses`). Read it from the response rather than guessing.
- **Name the display-title field literally `title`**, and point `titleObjectFieldName` at it. With any other name, the CMS content browser shows every entry as "Untitled Asset", although the entry, its GET, and its friendly URL are correct (verified 2026.q3.2). `title` is not a reserved name; `system: false` is also accepted.
- **The API never creates the `title` field.** A structure created through `object-admin` without it, even with `titleObjectFieldName: "title"`, names a field that does not exist, and every entry reads back without a title (*2026.Q4*). Always send it in `objectFields` as above. Map the name field of a migrated structure (`name`, `titol`, …) to `title`; never add a second field for the same purpose.
- **Send `title` and `title_i18n` on every entry write**, the default locale in `title` and each translation in `title_i18n`. Without them the asset shows as blank or `None` in the CMS.
- **Give every field its own ERC**, so a repeated batch or scripted write can upsert it.
- **Publishing later.** Without `status`, the definition is created as a draft; publish it with `POST /o/object-admin/v1.0/object-definitions/<id>/publish`. Repeatable-group relationships must be created in that draft state (see "Repeatable Groups").

#### Custom File Types (Verified on 2026.q3.5)

A file type is a structure in **`L_CMS_FILE_TYPES`** instead of `L_CMS_CONTENT_STRUCTURES`, with a required `file` Attachment field. Model it on the OOTB `CMSBasicDocument` (export it from the Objects admin), with these differences:

- **Drop the `visible` setting.** `visible` is allowed only on modifiable *system* definitions. On a custom one the create fails with `400 ObjectDefinitionSettingNameException.NotAllowedNames "The settings visible are not allowed"` (`ObjectDefinitionLocalServiceImpl:3997–4006`). `domain: space` and `acceptAllGroups: true` are accepted.
- **Leave `title` and `file` as custom fields** (no `system`) with ERCs of your own. `file`: `Attachment`, `required: true`, settings `acceptedFileExtensions: *`, `maximumFileSize: 100`, `fileSource: userComputerToCMSBasicDocument`, `showFilesInLibrary: false`.
- **The CMS offers it** in the Files section's creation menu and in its Type filter, for every Space it accepts, when it is non-system, `active`, `enableObjectEntryDraft`, `scope: depot`, approved and in `L_CMS_FILE_TYPES`. That is `ActionUtil.getFilesCustomDropdownItems` over the finder `C_OFI_A_E_S_S`.
- **Both creation paths work:** `POST /o/object-admin/v1.0/object-definitions` with `status: {"code": 0}`, or a site initializer's `object-definitions/` (no `status`; `publishObjectDefinitions` publishes it, and a re-run updates it in place).
- **Entries** go to `/o/c/<restContextPath>/scopes/<space>` like any structure, with `file: {"externalReferenceCode", "fileBase64", "name"}`. The file keeps the given ERC, and an entry without a folder lands in `L_FILES`.
- **An empty `Integer` field reads `0`, not `null`**, whether omitted or sent as `null`; the column stores `0`.
- **`enableObjectEntryHistory` is always `false` on create.** `ObjectDefinitionLocalServiceImpl.addCustomObjectDefinition` passes a literal `false` for it, whatever the body says, over `object-admin` and from a site initializer alike. An update honors the body, so the next initializer run (a PATCH) turns it on, and a fresh build then differs from a re-run. Write `false` in a definition file unless you also turn it on yourself afterwards. The OOTB file types have it on. Versioning, draft, schedule and comments are kept as sent. Verified on 2026.q3.5.

#### Which Spaces a Structure Accepts

| `objectDefinitionSettings` | Scoped entry write in an accepted Space | …in any other Space |
| --- | --- | --- |
| `acceptedGroupExternalReferenceCodes: <space-erc>[,…]` | `200` | `404` |
| `acceptAllGroups: true` | `200` | `200` |
| neither | `404` | `404` |

- **Only Asset Library ERCs are valid** in `acceptedGroupExternalReferenceCodes`. Adding a Site's ERC returns `400 "The value <groupId> of setting \"acceptedGroupIds\" is invalid for object definition …"`. This setting is **not** how content reaches a Site — `connected-sites` is (step 2).
- **A `PATCH` of the definition replaces the whole `objectDefinitionSettings` list.** A PATCH that sends a partial list, or (as seen) one carrying only `titleObjectFieldName`, can drop `acceptAllGroups` or `acceptedGroupExternalReferenceCodes`. From then on every entry write in the Space answers a bare `404`, while reads still work. Read the current settings, merge, and send the full list. `visible` and `sitemapable`, which the system structures carry, are refused on a custom definition; `domain: space` is accepted (*2026.Q4*).
- **Deleting the last accepted Space silently rewrites the setting to `acceptAllGroups: true`.** From then on the structure accepts entries in **any** Space, including ones never authorized. Deleting one of several accepted Spaces just shrinks the list. After deleting a Space, re-read and re-restrict every structure it accepted. Prefer an explicit `acceptedGroupExternalReferenceCodes` list over `acceptAllGroups` wherever the Spaces are known.

#### Repeatable Groups (Verified on 2026.Q4)

A block of fields that repeats inside one content item (the formats of a publication, related links, the repeatable fieldsets of a migrated Web Content structure) is a **repeatable group**:

- **Define the group** as its own object definition in the folder `L_CMS_STRUCTURE_REPEATABLE_GROUPS`, with `"scope": "depot"`, the same accepted-Spaces setting as its structure, and its own localized `title` field.
- **Attach it from the structure** with a relationship on the parent: `"type": "oneToMany"`, **`"edge": true`**, `"deletionType": "cascade"`. Create it while both definitions are drafts, then publish both. Liferay then adds `rootObjectDefinitionExternalReferenceCodes` (the structure's ERC) to the settings and, on the group, `allowStandaloneObjectEntry: true`; both definitions read back with `rootObjectDefinitionExternalReferenceCode`.
- **Create the item and its groups in one call.** `POST /o/c/<structurePlural>/scopes/<space>` with the relationship name as an array creates the children, linked:

  ```json
  {
  	"formats": [
  		{"file": 39584, "formatType": {"key": "pdf"}, "title": "Full guide (PDF)"},
  		{"externalUrl": "https://…", "formatType": {"key": "web"}, "title": "Web version"}
  	],
  	"title": "Metropolitan mobility guide"
  }
  ```

  Read them back with `nestedFields=formats&nestedFieldsDepth=1` on the parent. This works only for edge relationships.
- **Do not give new children an `externalReferenceCode` in that body.** With an ERC on each new child, the whole create answered a bare `404`; without, the same body worked. The likely reading, not confirmed in source, is that a nested ERC is looked up as an existing child to link.
- **A `PUT` of the item with a nested array answered `404`** after its children had been created without ERCs. A `PUT` or `PATCH` of the item without the nested arrays works. For seed data, delete the item (the `cascade` removes its children) and create it again. Editing one child in place was not tested.
- **Each published structure and group gets its own `liferay-mcp` tool set**, `c-<plural>`, with `postScopeScopeKey`, `getScopeScopeKeyByExternalReferenceCode`, `putScopeScopeKeyByExternalReferenceCode` and `deleteScopeScopeKeyByExternalReferenceCode`. Only the multipart upload of a raw file needs plain REST.

### 4. Create Folders

```bash
curl \
	--data '{
		"externalReferenceCode": "<folder-erc>",
		"parentObjectEntryFolderExternalReferenceCode": "L_CONTENTS",
		"title": "<Folder Title>"
	}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/headless-object/v1.0/scopes/<space-siteId-or-erc>/object-entry-folders" \
	--user "test@liferay.com:test"
```

- **Parents.** Use `L_FILES` for the Files section, or another folder's ERC to nest.
- **Scope.** The scope segment takes the Space's `siteId` or its ERC. Its `id` returns `404`.
- **Counts.** Read them with `GET /o/headless-object/v1.0/object-entry-folders/<id>?nestedFields=numberOfObjectEntries,numberOfObjectEntryFolders`.
- **Permissions.** Folders carry their own permissions, which matter for Guest search (`rules/guest-access.md`).

### 5. Create and Update Entries — Always Scoped

| Call | Result |
| --- | --- |
| `GET` / `POST /o/c/<plural>` (unscoped collection) | `409 "Conflict with getObjectEntriesPage"` / `"Conflict with postObjectEntry"` |
| `GET` / `POST /o/c/<plural>/scopes/<space-siteId-or-erc>` | `200` |
| `/o/c/<plural>/scopes/<space id>` (the `id`, not `siteId`) | `404` |
| `GET /o/c/<plural>/<entryId>` | `200` — reading by numeric id needs no scope |
| `GET /o/c/<plural>/by-external-reference-code/<erc>` | `409 "Conflict with getByExternalReferenceCode"` — scope it: `/scopes/<siteId>/by-external-reference-code/<erc>` |

Placement and files:

- **Folder:** set `objectEntryFolderId` or `objectEntryFolderExternalReferenceCode` (prefer the ERC, which is portable). Without either, the entry goes to `L_CONTENTS`.
- **Attachment by URL:** `"<field>": {"fileURL": "https://…", "name": "x.png"}` creates the file on the entry. It is **not** a Basic Document, even with `fileSource: "userComputerToCMSBasicDocument"`, and the `fileURL` read back is only the portal root; use `link.href`.

- **Draft:** `"status": {"code": 2}` in the create body stores the entry as a draft (verified on 2026.Q4.1, on a custom structure and on `L_CMS_BASIC_WEB_CONTENT`). A collection on a live page does not show it, while an approved entry in a Space the page lists appears at once.
- **Categories:** `taxonomyCategoryIds` takes categories from the CMS site's vocabularies (step 7). On a `PATCH` it replaces the list.

**Writing localized fields.** On a CMS structure, `PATCH` ignores the flat form of **every** localized field (`{"title": …}`, `{"summary": …}`): it returns `200` and writes nothing. Always `PATCH` `<field>_i18n`. `POST` and `PUT` accept the flat form. Two more differences:

- `PATCH` does **not** re-derive `friendlyUrlPath`; `PUT` does.
- `PUT` is a full replacement: it clears omitted fields and moves the entry back to the root folder when no folder is given.

**Comparing before a re-write.** Every PUT adds a version, so an import script compares the stored entry with what it would send first, and two read-back shapes make a naive comparison report every entry as changed:

- **A `RichText` field stores newlines as spaces.** `<p>a</p>\n<ul>` reads back as `<p>a</p> <ul>`. Send HTML with newlines already replaced by spaces, or normalize both sides.
- **A `MultiselectPicklist` is written as a list of keys and read back as a list of objects.** `["solar", "pulse"]` reads back as `[{"key": "solar", "name": "Solar Energy"}, …]`. Compare the sorted keys. A single `Picklist` reads back as one `{key, name}`.

Verified on 2026.q3.2 (2026-10-05): with both fixes, a second run of a 28-entry import wrote nothing.

### 6. Basic Documents (Files)

```bash
curl \
	--data '{
		"externalReferenceCode": "<doc-erc>",
		"file": {"fileURL": "https://…/image.jpg", "name": "image.jpg"},
		"title": "<Title>"
	}' \
	--header "Content-Type: application/json" \
	--request POST \
	--silent \
	--url "http://localhost:${PORT}/o/cms/basic-documents/scopes/<space-siteId>" \
	--user "test@liferay.com:test"
```

- **`file` is the only required field.** `{}` returns `400 "No value was provided for required object field \"file\""`. The document lands in `L_FILES`.
- **Moving.** `POST /o/cms/basic-documents/<id>/by-object-entry-folder-id/<folderId>/move` takes no body.
- **Actions.** Basic Documents and user-authored structures expose the same HATEOAS set: `get`, `update`, `replace`, `delete`, `move`, `move-replace`, `copy`, `copy-replace`, `duplicate`, `versions`, `expire`, `permissions`, `share`, `get-by-scope`. Only `move` was exercised.
- **Guest downloads.** A Guest also needs `DOWNLOAD_FILE` to get a usable `file.link.href` (`rules/guest-access.md`).
- **The file can carry a chosen ERC:** `"file": {"externalReferenceCode": "<file-erc>", "fileBase64": …, "name": …}` gives the file's `DLFileEntry` that ERC, in the Space's group. It sits in a hidden repository of the structure's portlet. An object field with `fileSource: CMSBasicDocument` can then link it by that ERC. Verified on 2026.q3.5.
- **An identical re-PUT adds a version** of the entry (`objectentry.version` 1 → 2, a second `objectentryversion`), though the file is untouched. Compare before you write.
- **An entry's `file.size` is a display string** (`"588 KB"`), not bytes. To compare a stored file, read `GET /o/headless-delivery/v1.0/documents/{file.id}?nestedFields=contentValue` as an administrator: it serves the file in the structure's hidden repository too, with `sizeInBytes` and the base64 content. `file.mimeType` can differ from the uploaded type (a `.srt` sent as `text/plain` is stored as `application/x-subrip`), so do not compare it. Verified on 2026.q3.5.
- **Unknown properties are dropped silently.** For example, a `description` on an External Video, which has only `title` and `videoURL`, answers `200` and reads back `null`. Verify a written field by reading it back.

#### Permissions on Entries, Folders and Files (Verified on 2026.q3.5)

- **The defaults are open to every signed-in user.** A new entry and folder in a Space grant **`User` VIEW**, besides Owner, Asset Library Administrator, Content Reviewer, Member, and a "CMS Administrator" role. To restrict an audience, replace the grants (`GET`, then `PUT` the full list) **without `User`**. Entries: `PUT /o/cms/basic-documents/{id}/permissions`, or `/o/c/<plural>/{id}/permissions`. Folders: `PUT /o/headless-object/v1.0/object-entry-folders/{id}/permissions`.
- **For the members of the Sites the Space is connected to**, grant the depot role **Asset Library Connected Site Member** (`L_ASSET_LIBRARY_CONNECTED_SITE_MEMBER`, `roleType: depot`): VIEW on the folder, and VIEW + `DOWNLOAD_FILE` on the entry. Users who belong to the Site only through a user group get it too (`DepotRoleContributor`; `UserBagFactoryUtil` counts inherited groups). Non-members then get `404`.
- **Access to the file follows the entry, not the `DLFileEntry`.** The file's own D&M rows (Guest and User with VIEW + DOWNLOAD) stay as they are and do not decide: `ObjectDLFileEntryModelResourcePermissionConfigurator` delegates `DOWNLOAD` to the entry. With the entry restricted, a non-member gets `401` on every `/documents/…` URL and `404` from `headless-delivery /documents/{id}`.
- **A signed-in user also holds Guest's permissions**, so a Guest grant on an entry opens it to every user as well.
- **Guest** with VIEW + `DOWNLOAD_FILE` can `GET /o/cms/basic-documents/{id}` and download. The by-ERC GET, the scoped list and the folder answer `403` with an empty body, which is the Service Access Policy (`rules/guest-access.md`).
- **Guest needs no VIEW on the entry's folder** to read the entry by id and download its file: verified on 2026.q3.5 with 8 entries whose folders grant only Asset Library Connected Site Member.
- **The Space's root folders `L_CONTENTS` and `L_FILES` keep their default `User` VIEW** (+ `SUBSCRIBE`). Restricting the folders you create leaves them open, so every signed-in user can open the empty root. They are portal-made: decide on purpose whether to restrict them too.
- **External Video has no `DOWNLOAD_FILE` action**, because it has no Attachment field (`resourceaction`: VIEW, UPDATE, DELETE, PERMISSIONS, history and discussion only). A Basic Document's grant copied onto a video must drop it. The download action of a file type is `DOWNLOAD_` plus its Attachment field's name (`ObjectFieldImpl.getAttachmentDownloadActionKey`).

#### Scripting a Bulk Upload (Verified on 2026.q3.5)

- **Sign in once instead of sending Basic auth.** Basic auth checks the password on every request, about 1.4 s each, against 5 ms for a signed-in session. Several hundred calls (compare, write, read back, and grant, per item) take minutes instead of seconds. Sign in with `POST /c/portal/login` (`login`, `password`, `p_auth` from the page's `authToken`), re-read the token, and send it as `x-csrf-token`. Note that each sign-in updates the user's `logindate`.
- **Dozens of PDFs at once can get the container OOM-killed.** Each PDF uploaded queues a PDF preview (`PDFPreviewableDLProcessor`, PDFBox). Uploading 33 PDFs into a portal whose Docker VM was shared with three other portals ended in an OOM kill (`docker inspect` → `OOMKilled=true`, exit 0, no restart). Nothing was lost, and a re-run of the compare-first script finished the upload. Check `docker stats` before a large upload.

#### Linking a File From a Structure's Attachment Field (Verified on 2026.Q4)

- **The field must use a CMS file source.** Set the `Attachment` field's `fileSource` setting to `CMSBasicDocument` (or `userComputerToCMSBasicDocument`). With `documentsAndMedia`, every write answers `400 "The value is invalid for object field"` **even with the right value**, because `ObjectEntryLocalServiceImpl._validateGroup` rejects Documents and Media sources on a depot group. A published field's `fileSource` can be fixed with `PUT /o/object-admin/v1.0/object-fields/{id}` and the full field body.
- **The value is the Basic Document's `file.id`**, read from its response. Neither the Basic Document entry's own `id` nor the id of a raw Documents and Media upload works: both answer the same `400`. (A `fileSource: CMSBasicDocument` field can also link a file by the ERC given to it, see above.)
- **Alternative upload path (not re-run):** upload the raw file with `POST /o/headless-delivery/v1.0/asset-libraries/<space-id>/documents` (`multipart/form-data`), then create the Basic Document with `"file": <documentId>` and a `folderId` under `L_FILES`. If the upload answers `409 "A document already exists with title X"`, list `GET /o/headless-delivery/v1.0/asset-libraries/<space-id>/documents`, paging by `totalCount`, and reuse the existing id. Prefer `fileURL` or `fileBase64` above, which need one call.

### 7. Vocabularies and Categories (Verified on 2026.Q3.1 and 2026.Q4.0)

Vocabularies the CMS can use must live in the internal **CMS site**. A vocabulary created in a Space or an ordinary site is not offered by the CMS, and its categories on a CMS entry answer `400 "Asset category X does not belong to the object entry's scope"`.

- **Resolve the site by ERC:** `GET /o/headless-admin-site/v1.0/sites/L_CMS`, then take its `id` (`name` `CMS`, friendly URL `/cms`). The id differs per instance (34445 on one 2026.Q3.1 portal, 20121 on a fresh 2026.Q4.0 bundle), so never hardcode it.
- **Create the vocabulary** with `POST /o/headless-admin-taxonomy/v1.0/sites/<cms-site-id>/taxonomy-vocabularies`:

  ```json
  {
  	"assetLibraries": [{"id": -1}],
  	"assetTypes": [{"required": false, "subtype": "AllAssetSubtypes", "type": "AllAssetTypes", "typeId": 0}],
  	"externalReferenceCode": "<vocabulary-erc>",
  	"name": "<Vocabulary Name>",
  	"projects": [{"id": -1}],
  	"visibilityType": "PUBLIC"
  }
  ```

  `assetLibraries: [{"id": -1}]` makes it available in every Space, and `projects: [{"id": -1}]` in every CMP project.
- **Categories** are then created under the vocabulary as usual, and put on entries with `taxonomyCategoryIds` (step 5).
- The CMS site also holds the CMP system vocabularies `L_CMP_PERSONAS` and `L_CMP_FUNNEL_STAGE` (`MANAGE_CMP_CAMPAIGNS_GUIDE.md`).

## Browsing and Searching Content

The CMS content browser uses the generic `GET /o/search/v1.0/search`, not a CMS endpoint. **A filter-only query needs `emptySearch=true`** — without it, `totalCount` is `0` under Basic auth and session alike:

```text
filter=cmsRoot eq true and cmsSection eq 'contents' and groupIds/any(g:g in (<siteId>)) and status in (0,2,3,1,7)
filter=folderId eq <folderId> and status in (0,2,3,1,7)
emptySearch=true
nestedFields=embedded,systemProperties.objectDefinitionBrief,file.previewURL,file.thumbnailURL,numberOfObjectEntries,numberOfObjectEntryFolders
```

Each item carries `entryClassName` (the structure's suffixed class name), and `embedded.systemProperties.scope` = `{"externalReferenceCode": "<space-erc>", "type": "AssetLibrary"}`. Folders come back with `entryClassName: com.liferay.object.model.ObjectEntryFolder`.

### Search Finds Depot-Role Grants Only for Members of the Space

A connected site's member who is **not a member of the Space** cannot find, through search, an entry or folder whose VIEW comes only from a depot role. Depot roles include **Asset Library Connected Site Member**, the grant "Permissions on Entries, Folders and Files" above recommends. The same user reads it by id, and through the type's own scoped list (`/o/c/<plural>/scopes/<space>`, `/o/cms/basic-documents/scopes/<space>`). Verified on 2026.q3.5.

**Why, from the index and the source:**

- A CMS entry's or folder's depot-role grants are indexed as **group roles of the Space**: `groupRoleId` `<spaceGroupId>-<roleId>`, for example `37063-20406`. Its regular-role grants (`User`, `Guest`) are indexed as plain `roleId` values. Read from the search engine's documents.
- At query time, `SearchPermissionCheckerImpl._createSearchPermissionContext` emits group-role terms only for the groups in the user's **user bag**, the groups they belong to, directly or through a user group (`:330–371`). A connected site's member belongs to the site, not to the Space, so `<space>-20406` is never in their query.
- `/o/search/v1.0/search?scope=<space>` sets the search context's group ids (`SearchResultResourceImpl:347`). That adds the contributed role only as a plain `roleId` term, which these documents do not carry, so `scope` changes nothing (verified).

**Measured:**

- For a connected site's member, the root `folderId eq <L_FILES id>` returned **0** of the Space's 17 folders, while `GET …/object-entry-folders/{id}` answered `200`.
- A flat search returned 8 of the 39 files that user reads through the type lists: only the ones that also carry a `Guest` grant.
- A throwaway file with these grants (no `User`) stayed out of the user's search after a `PATCH` reindexed it.
- **Once the user's user group was made a member of the Space** (`PUT /o/headless-asset-library/v1.0/asset-libraries/<space>/user-groups/<userGroupERC>`, `200`), the same search returned the file for that group's users and not for others. Membership has other effects too, including a notification per user; see "What Space Membership Adds" below.
- `GET /o/headless-asset-library/v1.0/asset-libraries` lists only the Spaces the user is a member of. `GET …/asset-libraries/<erc>` answers `200` either way.

**Consequences:**

- Anything that browses with search shows such a user an empty Space, including DXP's own CMS file selector ("No Results Found").
- That selector is `openCMSFileSelectorModal`, exported by `@liferay/fragment-impl/api`, so a page script can call it: `{groupId, allowedExtensions, config: {locator: {id, label, value}}, onSelect}`, where `embedded.file.id` is the DLFileEntry id. Its root view lists the `L_FILES` roots of **every** Space the user can search, whatever `groupId` says.
- To let these users browse, do one of three things: make them (or their user groups) **members of the Space**, browse through the type endpoints instead of search, or grant a regular role, which reaches everyone holding it.

### What Space Membership Adds (Verified on 2026.q3.5)

Measured with two throwaway users, one holding a regular role with no CMS grants and one holding another, each in a user group made a member of a Space, before and after:

| | Not a member | Member |
| --- | --- | --- |
| `GET /o/headless-asset-library/v1.0/asset-libraries` | no Space | the Space |
| `/web/cms` (the CMS app) | `302` to `/web/cms/assets`, which answers `404` | `200`: the CMS app with the Space under Spaces, Files, Contents, Recent Assets |
| Add a file (`POST /o/cms/basic-documents/scopes/<space>`) | `403` | `403` |
| Edit a file (`PATCH /o/cms/basic-documents/{id}`) | `403` | `403` |
| `GET …/asset-libraries/<space>/user-groups` | `404` | `200`: the other member groups |
| Search for items granted to a depot role | not found | found |

- **Read only.** The member holds the depot role Asset Library Member, whose grants are the per-item defaults a Space writes at creation: `VIEW`, `DOWNLOAD_FILE` and `ADD_DISCUSSION` on each entry, `VIEW` and `SUBSCRIBE` on each folder, and `VIEW` on the depot entry. There is nothing to add, update or delete. `ADD_DISCUSSION` lets members comment in the CMS app on entries with comments enabled. Replacing an item's grants for the roles you manage, as "Permissions on Entries, Folders and Files" does, leaves these rows in place.
- **The CMS app.** `CMSPersonalMenuEntry.isShow` adds the CMS entry to the personal menu for a member of any Space (`getDepotEntryGroupIds(…, TYPE_SPACE)`), and the CMS pages open for them.

**Every member is notified, once per Space.** The site CMS initializer's model listeners write a website notification ("You have been invited to collaborate in the X space", portlet `com_liferay_depot_web_portlet_DepotAdminPortlet`, payload `{"classPK": <depotEntryId>, "notificationType": 0}`):

- to each user of a user group when the group joins the Space (`UserGroupModelListener._onAfterAddAssociation`);
- to a user who joins a user group that is already a member (`UserModelListener._onAfterAddAssociationUserGroup`). So a build that makes groups members **before** creating their users still notifies each user, when the user joins the group;
- to a user added to the Space directly, unless they created it (`_onAfterAddAssociationGroup`).

**These notifications cannot be handled over REST.** `GET /o/headless-user-notification/v1.0/my-user-notifications` returns them with `type: 0` and **no `message`**: rendering one fails with `NullPointerException … ThemeDisplay.getPathFriendlyURLPublic()` in `DepotEntryUserNotificationHandler.getLink`, logged as `ERROR [BaseUserNotificationHandler:79] Unable to interpret notification`, because REST has no theme display. The DTO carries no portlet id and no payload either, so nothing identifies them. `PUT /user-notifications/{id}/read` exists, but no REST call deletes a notification. A module can find them with `UserNotificationEventLocalService.getTypeNotificationEvents(DepotPortletKeys.DEPOT_ADMIN)`, filtered on the company and the payload's `classPK`, and archive them with `updateUserNotificationEvent(uuid, companyId, true)`, which is what the REST read calls. Deleting the user deletes theirs. Removing the user from the Space makes the handler delete it the next time it renders (`getBody`; read from source, not measured).

`GET /o/cms/bulk-action-tasks/` lists the CMS background jobs (bulk move, copy, delete). The body that creates one is unverified.

## Batch CET Path (Verified on 2026.q3.1)

To make a whole Space reproducible, use one `batch` CET (`BATCH_OBJECT_CLIENT_EXTENSION_GUIDE.md` for the project layout, the top-level `assemble`, and the entry file shape). CMS specifics, in file order:

```text
00-00-space.batch-engine-data.json        className com.liferay.headless.asset.library.dto.v1_0.AssetLibrary — {name, type: "Space"} is enough
00-NN-picklist-<name>.batch-engine-data.json   className com.liferay.headless.admin.list.type.dto.v1_0.ListTypeDefinition
01-00-folders.batch-engine-data.json      className com.liferay.headless.object.dto.v1_0.ObjectEntryFolder — parameters.scopeKey = <space-erc>
02-NN-struct-<name>.batch-engine-data.json     className com.liferay.object.admin.rest.dto.v1_0.ObjectDefinition — as in step 3
03-NN-entries-<name>.batch-engine-data.json    className com.liferay.object.rest.dto.v1_0.ObjectEntry — parameters.scopeKey = <space-erc>
```

- **Folders and entries need `scopeKey`** (the Space's ERC) in `parameters`. Without it: `"No scope key was provided for the ... entry"`.
- **Entries.** Place them by `objectEntryFolderExternalReferenceCode`, and put custom fields under `properties`.
- **Scopes.** The OAuth companion needs `Liferay.Headless.Batch.Engine.everything`, `Liferay.Object.Admin.REST.everything` and `Liferay.Headless.Object.everything`, plus `Liferay.Headless.Admin.List.Type.everything` if a field is a picklist.
- **One file failing stops every later file.** Check for one `Successfully deployed batch engine file` log line per file, then re-read the records. Redeploying twice with no `Duplicate name` proves the field ERCs are in place.
- **The connection to a Site is not in the batch.** Do step 2 after deploying.

## Deleting

- **Deleting a Space** (`DELETE .../asset-libraries/<space-erc>` → `204`) removes its entries, Basic Documents, folders, and Site connections, but **not** its structures, which are company-scoped definitions. Delete them explicitly, and re-check the `acceptAllGroups` rewrite above for any you keep.
- **On the HSQLDB development database, deleting a CMS structure can hang forever** (2026.q3.2, twice). The chain is `ObjectDefinitionModelListener.onBeforeRemove` (in `com.liferay.site.cms.site.initializer`) → `PortalImpl.getClassNameId` → `ClassNameLocalServiceImpl.addClassName`. It needs a Tomcat restart, and leaves the definition half-deleted: every read then returns `400 "Someone may be trying to circumvent the permission checker…"`. Avoid deleting CMS structures on HSQLDB. Behavior on a production database was not tested.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| A page bound to a structure renders nothing, even for an admin | The Space is not connected to the Site | `PUT …/asset-libraries/<space-erc>/connected-sites/<site-erc>` (step 2) |
| Entries show as "Untitled Asset", blank or `None` | The name is not in a localized field named `title`, or `title` was left empty | Name the field `title`, point `titleObjectFieldName` at it, and send `title` and `title_i18n` on every entry |
| Entries read back with no `title` at all, although you sent it | The structure was created without a `title` field | Add a localized `title` Text field |
| Every entry write in the Space answers a bare `404`, reads still work | The accepted-Spaces setting was dropped, typically by a PATCH that replaced `objectDefinitionSettings` | PATCH the full merged settings list back |
| `409` on a collection or by-ERC call | Called without a scope | Add `/scopes/<space-siteId-or-erc>` |
| `400 The value is invalid for object field "<attachment>"` | The Basic Document's entry `id` or a raw upload id was passed | Pass the Basic Document's `file.id` |
| Same `400`, with the right `file.id` | The field's `fileSource` is `documentsAndMedia`, which a depot rejects | Set `fileSource` to `CMSBasicDocument` (`PUT /object-fields/{id}` with the full field) |
| Vocabulary visible on a site but missing in the CMS | Created in a Space or an ordinary site | Create it in the `L_CMS` site with `assetLibraries` and `projects` set to `[{"id": -1}]` |
| `400 Asset category X does not belong to the object entry's scope` | A site category was put on an entry scoped to a depot | Use a category from a CMS site vocabulary |
| `404` on a create with nested repeatable-group items | A new child carries an `externalReferenceCode` | Leave ERCs off new nested children |
| `404` on a `PUT` with nested repeatable-group items | The stored children do not match the body | Update without the nested arrays, or delete and recreate seed items |
| `PATCH` answers `200` but a localized field is unchanged | The flat form of a localized field was sent | PATCH `<field>_i18n` |

## Not Verified

- The Control Panel path and label of the CMS app.
- One Space connected to several Sites.
- Request bodies for `copy`, `duplicate`, `expire`, `versions` and bulk tasks.
- Whether the CMS UI adds a `title` field to structures it creates.
- Editing one repeatable-group child in place.
- Whether a Data Set or Form Container targets a CMS structure exactly like a plain object. It should, since it is one, but this was not exercised.

## Success Signal

- The Space exists, with its `siteId` recorded.
- Every structure is `approved` and accepts exactly the intended Spaces.
- Entries and folders read back in the right place.
- `connected-sites` lists every Site that renders the content.
- A page bound to a structure shows its entries to an admin, and to the intended audience once permissions are granted (`ROLES_PERMISSIONS_GUIDE.md`).
