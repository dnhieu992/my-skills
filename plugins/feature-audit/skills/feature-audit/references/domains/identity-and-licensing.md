# Domain: identity and licensing

Tags: licensing, activation, hardware-id, fingerprint, device-binding, entitlement, trial

## Machine identity
- Which values make up the fingerprint? For each: what event changes it (USB or extra disk, NIC added or removed, Wi-Fi vs ethernet, VM clone or migration, container recreate, BIOS update, board swap, OS reinstall, running without root)?
- Is any value chosen by position ("first disk", "first NIC") from a listing whose order isn't guaranteed? Are removable, virtual, loopback and docker interfaces filtered?
- Does reading a value need privileges the service may not have? What does the library return then (empty string, "Default string", "-")? Do placeholder values make many machines share one ID?
- Is there tolerance (k of n values must match) or does one changed value lock the user out?
- If the formula changes in a new version, do already-issued licenses still match? Is there a test pinning a real known ID across versions?

## Activation flow
- Can the request code be generated in a state that differs from normal running (USB plugged in, different user, inside vs outside a container)? Is that state shown to the user before they send it?
- Re-activation: what happens to the old license? Can a user activate twice by accident and get two different IDs?
- Offline activation: how is the code transported, and can it be corrupted by copy-paste (line breaks, whitespace)?

## Validation at runtime
- When is the license checked: boot only, periodically, per request? What if the check service is down at that moment: fail closed, fail open, grace period? For how long?
- Is "licensed" cached? Does the cache ever expire? Does stopping the license service leave the product licensed forever?
- Restarting the license service: does it re-check the ID and crash-loop if it changed? Does the supervisor give up?
- Expiry: inclusive or exclusive? Which timezone? What does a clock set backwards or forwards do?

## Messages and support
- Can the user and support tell apart: expired, wrong machine, tampered, service unreachable, missing verification key?
- Is there one log line that prints the computed ID and which components changed (without secrets)?
- Can support decode a request code or license to see which machine it was made for?
