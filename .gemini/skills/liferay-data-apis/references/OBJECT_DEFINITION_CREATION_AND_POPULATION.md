# Objects: Create, Publish, Populate

Over REST with `object-admin` and `/o/c/<plural>`. For a reproducible site, author the same DTOs as files in a site initializer instead (`rules/site-initializer-format.md` → "Objects and Picklists"); for bulk loads, `BATCH_OBJECT_CLIENT_EXTENSION_GUIDE.md`. Write scripts in whatever language suits the task; the payloads below are what matter.

## 1. Create the Definition

`POST /o/object-admin/v1.0/object-definitions`

```json
{
  "active": true,
  "enableCategorization": true,
  "enableComments": true,
  "enableIndexSearch": true,
  "enableLocalization": false,
  "enableObjectEntryDraft": true,
  "enableObjectEntryHistory": true,
  "externalReferenceCode": "EMAIL",
  "label": {"en_US": "Email"},
  "name": "Email",
  "panelCategoryKey": "control_panel.users",
  "pluralLabel": {"en_US": "Emails"},
  "portlet": true,
  "scope": "company",
  "titleObjectFieldName": "subject",
  "objectFields": [
    {"DBType": "String", "businessType": "Text", "externalReferenceCode": "EMAIL_SUBJECT", "indexed": true, "label": {"en_US": "Subject"}, "name": "subject", "required": true},
    {"DBType": "String", "businessType": "Text", "externalReferenceCode": "EMAIL_ACTION_TYPE", "indexed": true, "indexedAsKeyword": true, "label": {"en_US": "Action Type"}, "name": "emailActionType", "required": true},
    {"DBType": "String", "businessType": "LongText", "externalReferenceCode": "EMAIL_BODY", "label": {"en_US": "Body"}, "name": "body"},
    {"DBType": "Date", "businessType": "Date", "externalReferenceCode": "EMAIL_SENT", "indexed": true, "label": {"en_US": "Sent"}, "name": "sent"}
  ]
}
```

- Set a readable `externalReferenceCode` on the definition **and every field**, so scripts and batch files can upsert by it.
- `indexedAsKeyword: true` on fields used for exact filtering and facets (commerce filtering included).
- `accountEntryRestricted: true` limits entries to the owning account; a Form Container does not bypass it.
- **Reserved field names** (`status`, `id`, `creator`, `keywords`, `userId`, …) are rejected; prefix them (`emailStatus`). Inside a site initializer this rolls back the whole site.
- A `"state": true` picklist field needs `defaultValue` and `defaultValueType` settings (`rules/site-initializer-format.md`).
- An **`Aggregation`** field (`function: COUNT` over a relationship) is computed server side and ignores entry permissions — the way to show counts to Guest (`rules/guest-access.md`). It reads back as a string.
- `enableObjectEntryDraft: true` is required before anything can store entries as drafts.
- Business types seen in this pack: `Text`, `LongText`, `RichText`, `Integer`, `Decimal`, `PrecisionDecimal`, `Date`, `DateTime`, `Boolean`, `Picklist`, `MultiselectPicklist`, `Attachment`, `Aggregation`.

## 2. Publish

`POST /o/object-admin/v1.0/object-definitions/{id}/publish`, then confirm `GET …/object-definitions/{id}` shows `status.code` `0` (`approved`). Alternatively send `"status": {"code": 0}` in the create body to publish at once. Read `restContextPath` from the response (`/o/c/<plural>`) rather than guessing it.

## 3. Entries

| Action | Call |
| --- | --- |
| Create | `POST /o/c/<plural>` with the field values at the top level, plus an `externalReferenceCode` |
| Read / update / delete | `GET`, `PATCH`, `PUT`, `DELETE /o/c/<plural>/{id}` |
| By ERC | `/o/c/<plural>/by-external-reference-code/{erc}` |
| List | `GET /o/c/<plural>?page=&pageSize=&filter=&sort=` (`rules/headless-apis.md` → "Common Parameters") |

- Dates: ISO 8601 with `Z` (`"2024-03-27T10:00:00Z"`).
- **Delete all entries:** fetch the first page and delete each item, repeating until the page is empty.
- Unknown field names are ignored silently, so read an entry back after the first write.

## 4. Relationship Fields

A one-to-many relationship adds a field to the **child**, named for the relationship and the **parent**:

| Parent | Field on the child | Example |
| --- | --- | --- |
| Custom object | `r_<relationshipName>_c_<parent>Id` (parent name, first letter lowercase) | `r_eventRegistrations_c_eventId` |
| System object | `r_<relationshipName>_<parentKey>Id` | `r_accountToEmail_accountEntryId`, `r_commerceOrderToFinance_commerceOrderId` |

- Write the parent's numeric id as a **plain integer** (`"r_accountToEmail_accountEntryId": 38660`). A wrong field name is ignored: the entry saves with the FK `0` and a `200`.
- Each FK has an **ERC twin** (`r_eventRegistrations_c_eventERC`), which OData relationship filters need.
- To show the parent's details, read the FK and call the parent's API (e.g. `GET /o/headless-admin-user/v1.0/accounts/{id}`), or use dot notation in a Data Set column (`MANAGE_DATA_SETS_GUIDE.md`).
- Batch files can link by ERC instead (`BATCH_OBJECT_CLIENT_EXTENSION_GUIDE.md`).
