# Headless API Quirks: Users, Accounts, Orders

Base paths, flags and scopes for every module: `rules/headless-apis.md`. Guest access and Service Access Policies: `rules/guest-access.md`. In browser code, call these with `Liferay.Util.fetch`, which carries the session and CSRF token.

## A User's Roles (`my-user-account`)

`GET /o/headless-admin-user/v1.0/my-user-account` does **not** return one flat role list. Roles are nested by where they were assigned, so flatten them before checking:

```javascript
const user = await Liferay.Util.fetch('/o/headless-admin-user/v1.0/my-user-account').then((res) => res.json());

const allRoles = [
    ...(user.roleBriefs || []),
    ...(user.accountBriefs || []).flatMap((a) => a.roleBriefs || []),
    ...(user.organizationBriefs || []).flatMap((o) => o.roleBriefs || []),
    ...(user.siteBriefs || []).flatMap((s) => s.roleBriefs || []),
    ...(user.userGroupBriefs || []).flatMap((g) => g.roleBriefs || [])
];

const isDealer = allRoles.some((role) => role.name === 'Dealer');
```

## B2B Account Onboarding

1. **Create the account:** `POST /o/headless-admin-user/v1.0/accounts` with `{"name": "...", "type": "business", "status": 0, "taxId": "..."}`.
1. **Add a postal address:** `POST /accounts/{accountId}/postal-addresses`. Validation is strict:
   - `addressCountry` must equal Liferay's country `name` (`"United Kingdom"`, not `"GB"`).
   - `addressRegion` must equal Liferay's region name (UK: `"London, City of"`, not `"Greater London"`). A mismatch is `400 "Region not found"`, so wrap this call so it cannot abort the whole onboarding (data from Google Places often does not match).
   - `addressType` is a lowercase list type key (`"billing"`, `"shipping"`).
1. **Add an existing user:** `POST /accounts/{accountId}/user-accounts/by-email-address/{email}`. The id-to-id form `POST /accounts/{accountId}/user-accounts/{userId}` returns `405`.
1. **Grant an account role by ERC:** `POST /accounts/{accountId}/account-roles/by-external-reference-code/ACCOUNT_ADMINISTRATOR/user-accounts/{userId}`.
1. **Add the account to an account group** (for pricing or visibility): `POST /account-groups/by-external-reference-code/{groupErc}/accounts/by-external-reference-code/{accountErc}`.

## Orders for the Current Account

- Current account in the browser: `Liferay.CommerceContext.account.accountId` (check `Liferay.CommerceContext.account` exists).
- `GET /o/headless-commerce-admin-order/v1.0/orders?nestedFields=orderItems&pageSize=100` returns orders with their line items.
- `filter=accountId eq …` is not reliable on this endpoint across releases; filter client side on `order.accountId`.
- To join orders to a custom object (e.g. a financing record), relate the object to Commerce Order and match `order.id` against the relationship field (`r_commerceOrderToFinance_commerceOrderId`; naming rules in `OBJECT_DEFINITION_CREATION_AND_POPULATION.md`).

## Web Content Fields From a Display Page

A fragment on a Display Page Template that needs fields it cannot map (a Geolocation field, for example) can read the article itself: take the structured content id from the last URL segment, then `GET /o/headless-delivery/v1.0/structured-contents/{id}` and find the field in `contentFields` (a geolocation value is at `contentFieldValue.geo.latitude` / `.longitude`). Skip it in edit mode. For **object** entries, prefer FreeMarker's `INFO_ITEM` (`liferay-ui-fragments/references/MANAGE_FORM_CONTAINERS_GUIDE.md` → "On a Display Page Template").
