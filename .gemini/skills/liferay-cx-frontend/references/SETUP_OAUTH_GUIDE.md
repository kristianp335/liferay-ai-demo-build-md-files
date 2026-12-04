# OAuth for Client Extensions

Covers the companion OAuth entry a client extension needs to call Liferay's Headless APIs, and the browser-side client a fragment or widget uses to call a client extension. Scope strings: `rules/oauth-scopes.md`. Which OAuth type each CET needs: `rules/client-extension-types.md`.

## Pick the OAuth Type and Scopes

- **Microservice handler CETs** (`objectAction`, `workflowAction`, `notificationType`, `objectEntryManager`, `objectValidationRule`) use `oAuthApplicationUserAgent`. Put the OAuth entry's **top-level key** — not its `name` — in the CET's `oAuth2ApplicationExternalReferenceCode`.
- **Deploy-time CETs** (`siteInitializer`, `batch`) use `oAuthApplicationHeadlessServer`, referenced by the CET's `oAuthApplicationHeadlessServer` field.
- Pick the minimum scopes from `rules/oauth-scopes.md`. Examples: an object action that reads and writes entries needs `Liferay.Headless.Object.everything` (+ the object's `c_<name>.everything`); a site initializer needs `Liferay.Headless.Admin.Site.everything`, `Liferay.Headless.Admin.Content.everything`; a batch import needs `Liferay.Headless.Batch.Engine.everything`.

Deploy the project; both entries register together.

## Get a Token by Hand (Testing)

The client ID and secret are shown in Control Panel → OAuth 2 Administration.

```bash
curl \
	--data "grant_type=client_credentials" \
	--silent \
	--url "http://localhost:${PORT}/o/oauth2/token" \
	--user "<clientId>:<clientSecret>" \
	| jq '{access_token, token_type, expires_in}'
```

## Call a Client Extension From Browser Code

`Liferay.Util.fetch` carries the session cookie, which the CET's own origin will not accept. Use the OAuth2 client: it exchanges the session for a token against the `oAuthApplicationUserAgent` entry and sends it as a Bearer header. The CET receives that token and can use it to call Liferay's Headless APIs **as that user**.

The name passed in is the OAuth entry's top-level key in `client-extension.yaml`.

There are **two entry points with different signatures**:

```javascript
// Global — synchronous
const client = Liferay.OAuth2Client.FromUserAgentApplication('acme-chat-oauth');

// ES module (e.g. at the top of a fragment's index.js) — async, resolves the app profile over HTTP
import * as OAuth2Client from '@liferay/oauth2-provider-web/client';
const client = await OAuth2Client.FromUserAgentApplication('acme-chat-oauth');
```

Missing the `await` on the module form makes the next line call `.fetch()` on a Promise.

`client.fetch()` differs from `fetch`, and each difference fails without naming its cause:

- **It returns parsed JSON, not a `Response`**, when the content type is JSON (the `Response` otherwise). Calling `.json()` on the result throws `TypeError`.
- **A non-2xx response rejects** with the `Response`. There is no `response.ok` to check; use `try`/`catch`.
- **It refuses URLs outside the application's registered `homePageURL`**, so the OAuth entry must cover the origin the page is served from.

```javascript
try {
	const data = await client.fetch('https://acme-chat-prd.lfr.cloud/api/ask', {
		body: JSON.stringify({message: 'Hello'}),
		headers: {'Content-Type': 'application/json'},
		method: 'POST'
	});
}
catch (response) {
	console.error(`Request failed: ${response.status}`);
}
```

Source: `js/client/OAuth2Client.ts` and `js/client/liferay.ts` in `modules/apps/oauth2-provider/oauth2-provider-web`.

## Verify and Troubleshoot

- Control Panel → OAuth 2 Administration lists the application as Active.
- Gogo shell (`telnet localhost 11311`, then `lb | grep <prefix>`): both the OAuth application bundle and the CET bundle are `ACTIVE`. `diag <id>` explains one that is not.

| Symptom | Check |
| --- | --- |
| 401 | The OAuth entry is deployed and `ACTIVE`; the token is valid |
| 403 | Scope too narrow — add it from `rules/oauth-scopes.md`; then the Service Access Policy (`rules/guest-access.md`) |
| ERC not resolved | `oAuth2ApplicationExternalReferenceCode` must equal the OAuth entry's top-level key, not its `name` |
