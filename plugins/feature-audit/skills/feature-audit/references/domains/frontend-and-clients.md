# Domain: frontend and clients

Tags: frontend, web, mobile, ui-state, store, offline, client-cache, error-display

## State and staleness
- A tab open for days: do tokens refresh, do flags (license, permissions, feature toggles) update, does the overlay or banner clear once the backend recovers?
- Global stores: who resets the state on logout, tenant switch, or account switch?
- Two tabs or two devices editing the same thing: last write wins silently?
- Cached API responses (service worker, HTTP cache, query cache): when do they expire? Can an old deploy's bundle call a new API?

## Errors
- Does the UI branch on the real cause (reason code) or only on the HTTP status?
- One failing request repeated by polling or many components: does it cause a toast storm or a redirect loop?
- Is every error message true and actionable? Does it say what the user can do?
- Partial failure: half the page loads, half errors. Is that state clear, or does it look like empty data?

## Input and interaction
- Double click and repeated submit: is the action disabled while pending, and is the backend idempotent anyway?
- Navigation mid-request: do late responses overwrite newer state?
- Unicode, right-to-left text, very long values, paste with hidden whitespace, different locale number and date formats, user timezone vs server timezone.

## Offline and slow networks
- What happens offline or on a very slow connection: spinner forever, retry, queued action?
- Uploads: resumable? What if the tab closes mid-upload?

## Compatibility
- Old app versions still installed (mobile) calling the new API?
- Browser differences that matter for this feature (storage limits, private mode, clipboard, camera permissions)?
