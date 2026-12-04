# Analytics (LDP) and the Analytics SDK

Liferay Analytics Cloud, now Liferay Data Platform (LDP), receives events from the Analytics SDK that DXP loads on the pages of every site it tracks. This guide covers the DXP side: connecting the instance, calling the SDK safely from fragment or client extension code, real-time segments, and proving that an event arrived.

The SDK behavior below was verified live on 2026.q3.2 (2026-09-17). The connection procedure is the GUI path on 2026.q3.2.

This guide says **how** to track. When to fire is elsewhere: whether a Form Container was really submitted is `liferay-ui-fragments/references/MANAGE_FORM_CONTAINERS_GUIDE.md` (the `innerText` watcher), and which SSE event ends a chatbot turn is `liferay-ai-hub/references/LIFERAY_AI_HUB_GUIDE.md`.

## Prerequisites — Connect the Instance

DXP must be reachable on a public URL; on a local bundle, put a tunnel in front of it.

1. In LDP, add this instance as a **Data Source** and copy its token.
1. In DXP, Control Panel → Instance Settings → **Analytics Cloud**: paste the token and save.
1. In LDP, select the sites to track.
1. Rename the Data Source to something specific. In a shared LDP workspace, a generic name cannot be told apart from everyone else's.

## Workflow

### 1. Detect the SDK Before Every Call

Until `Analytics.create()` has run during the site's bootstrap, `window.Analytics` is only `{create}`; it is then replaced by the SDK instance. On a site that is not connected, it never is, and the official documentation warns that a fragment using Analytics breaks there. Test before any call:

```javascript
if (typeof window.Analytics?.track === 'function') {
	// safe to call
}
```

### 2. `Analytics.track(eventName, properties)`

`track` is the documented API (learn.liferay.com → Analytics Cloud → Touchpoints → Tracking Events). `Analytics.send(id, appId, props)` is only a wrapper that calls `track`; use it only when its categorization argument is actually needed.

**Values must be a string, number, or boolean, at most 1024 characters.** Anything else makes the SDK throw an uncaught exception into the caller (`Attribute must be a String, Number, or Boolean.`, or `… exceeds maximum length of 1024`), and nothing is sent. Normalize every value, and wrap the call so that analytics never breaks the main flow:

```javascript
function trackSafely(eventName, properties) {
	if (typeof window.Analytics?.track !== 'function') {
		return;
	}

	const clean = {};

	for (const [key, value] of Object.entries(properties || {})) {
		if (value === null || value === undefined) {
			continue;
		}

		let text = Array.isArray(value) ? value.join(',') : value;

		if (typeof text === 'object') {
			text = JSON.stringify(text);
		}

		clean[key] = typeof text === 'string' ? text.slice(0, 1024) : text;
	}

	try {
		window.Analytics.track(eventName, clean);
	}
	catch (error) {
		console.warn('Analytics.track failed', error);
	}
}
```

**Read property values from the DOM with `textContent`, not `innerText`.** `innerText` applies CSS, so a mapped editable styled `text-transform: uppercase` sends `NOVACORP` instead of the stored `Novacorp`, and the LDP breakdown no longer matches the data (verified on 2026.q3.2). Better still, publish raw values as data attributes from FreeMarker (`INFO_ITEM.externalReferenceCode`, `objectEntryId`). The Form Container success watcher's `document.body.innerText` is the opposite case: there `textContent` would match the script's own source.

**A redirect right after `track` does not lose the event. Add no delay.** `track` writes the event, already timestamped, to `localStorage` (`ac_message_queue`) synchronously. `QueueFlushService` sends the queue about every 2 s and removes a message only after a `200`. There is no `sendBeacon` and no `keepalive`, so a navigation aborts a send in progress, but the message stays queued and leaves from the next page on the same domain.

### 3. Name Events per Participant

In a shared LDP workspace or instance, suffix every custom event with an identifier of its author (`whitePaperDownloaded_FBO`). Otherwise the reports mix everyone's events. Name saved analyses the same way.

### 4. Real-Time Segments

```javascript
const ercs = await window.Analytics.segment.getRealTimeSegmentExternalReferenceCodes();
```

The Promise resolves to an array of the ERCs of the visitor's real-time segments. **Confirmed live on 2026.q3.2 but absent from the official documentation**, so detect `window.Analytics?.segment` before calling it, and say so to the user.

In LDP, a segment's ERC is editable on its detail screen and accepts only lowercase letters and dashes. Set a readable one (`white-paper-readers`) before writing code against it, rather than keeping the generated value.

## Not Covered

The LDP REST API (reports, segment creation) is not covered. Use the LDP interface for both.

## Success Signal

1. In DevTools → Network, enable **Preserve log** (a redirect clears the panel) and filter on the Analytics Cloud domain.
1. Trigger the event. Expect the request within about 2 s of the **next** page loading, not before the redirect.
1. In LDP, Events → **Event Analysis**: Analyze = the suffixed event name, Breakdown = a useful property (such as `pageTitle`), Save Analysis, range "Last 24 hours", then **Download Reports**. Check the row in the downloaded file, not only on screen.

An empty report proves nothing. Generate at least one real event first.

### Without a Human at the Browser

An agent can prove steps 1–2 itself with a headless Chrome (`rules/guest-access.md` → "Verify as the Visitor" for the setup):

- **Spy on `track` before the SDK exists.** `Analytics.create()` replaces `window.Analytics`, so wrap it from `evaluateOnNewDocument` with an `Object.defineProperty(window, 'Analytics', {set(value) {…}})` setter that wraps `value.track` when it appears and records each `(name, properties)`.
- **Assert on the response, not only the call.** Record the `POST`s to the Analytics Cloud host (`*.lfr.cloud` on 2026.q3.2) whose `postData()` contains the event name, and check that each answered `200`. Each carries the event with `"applicationId": "CustomEvent"`, `eventId` = the name and your `properties`.
- **A residual `ac_message_queue` in `localStorage` after ~6 s means the sends are failing**: look at the console for a CORS error before suspecting the SDK.

Verified on 2026.q3.2 (2026-10-05). This proves the event left the browser and was accepted; it does not replace step 3 in LDP.

## References

- Tracking events: learn.liferay.com → Analytics Cloud → Touchpoints → Tracking Events.
