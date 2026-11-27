# Failure-mode checklist

Ask each question of every changed component and every boundary. Answer with `file:line` or mark `UNKNOWN`.

## 1. Environment and identity
- Does anything derive identity or keys from hardware or OS data (disk serial, MAC, hostname, machine-id, CPU, board serial, IP)? What changes it: USB or extra disk, NIC added or removed, Wi-Fi vs ethernet, VM clone, container recreate, motherboard swap, OS reinstall, running as a different user (some values need root)?
- Are removable, virtual or loopback devices filtered out? Is the selection rule explicit, or "first in the list"?
- Does it behave the same on every target platform and arch (Linux distro, macOS, Windows, ARM, inside Docker vs on the host)?

## 2. Ordering and selection
- Any `[0]`, `.first()`, `LIMIT 1`, or "pick one" over a collection whose order isn't guaranteed (OS listings, DB queries without `ORDER BY`, hash maps, parallel results, API pages)?
- Any logic that depends on event or message order across services or queues?

## 3. Time
- Clock wrong, jumping (NTP sync, manual change), or drifting between machines?
- Timezones: server vs DB vs client vs container; DATETIME stored without zone; "today" computed in different zones.
- Expiry and boundaries: off-by-one at midnight, end-of-month, DST, leap day; is `exp` inclusive?
- Timers and timeouts using wall clock instead of monotonic time?

## 4. Dependencies down, slow or restarting
- For each outbound call (DB, cache, queue, other service, third-party API, license server): is there a timeout? What happens when it fails: block, allow, retry, hang, crash?
- Retries: bounded? backoff? Does the client's own reconnect backoff keep failing after the dependency is back?
- Fail-open or fail-closed: is that a deliberate choice, and is it right for this feature (security features usually fail closed; availability features often fail open with a limit)?
- Is the "last known good" state cached? For how long, and what if it's stale?

## 5. Boot, restart and lifecycle
- If this starts before its dependencies, does it recover on its own, and how fast?
- Does a blocking startup step delay health checks so the orchestrator kills it?
- Crash mid-operation: is the half-done state recoverable? Are operations idempotent?
- Does a supervisor (systemd, Docker, k8s) give up after N restarts and leave it permanently down?
- Are config or env changes picked up only after a recreate or restart that nobody will do?

## 6. Errors across boundaries
- Trace each error from where it starts to what the end user finally sees. Is a status swallowed or rewritten (503 → 401, timeout → generic 500, specific error → "something went wrong")?
- Does the caller react to the real cause, or to a misleading one (for example, logging the user out on a license error)?

## 7. State and staleness
- Long-open tabs, cached flags in a frontend store, expired tokens, in-memory singletons, caches without invalidation.
- After the backend recovers, does the UI or service recover by itself, or only after reload or restart?
- Multiple instances: is state local to one process when it should be shared?

## 8. Upgrade and existing data
- Do old data, keys, files, DB rows, config files and identities still work after the upgrade?
- Is there a migration? Is it safe to run twice, safe to interrupt, reversible?
- Does the installer or upgrader overwrite something it should keep (secrets, user config, generated keys)?
- Does changing a formula (hash, ID, fingerprint, serialization) silently invalidate what already exists in the field?
- Mixed versions: old client with new server, and the reverse, during a rolling deploy.

## 9. Concurrency and repetition
- Double click, two tabs, parallel requests, retries overlapping the original call, cron overlapping itself, the same job on two workers.
- Read-modify-write without locking or transactions; unique constraints that are missing.

## 10. Input and limits
- Empty, null, huge, unicode, special characters, negative numbers, unexpected types.
- Pagination ends, very large result sets, memory or file-size limits, request-body limits.
- Resource exhaustion: disk full, too many open files, GPU or CPU busy, rate limits.

## 11. Security
- AuthN and AuthZ on every new endpoint or action; can a user reach another tenant's data?
- Secrets in logs, URLs, error messages, client bundles or the repo.
- Injection: SQL, shell, path traversal, template injection; unsafe deserialization.
- Can a local user or a modified client bypass the check (for example, editing a file, changing the clock, replaying a token)?

## 12. Observability and supportability
- When it fails in the field, is there one log line that names the real cause, with the values needed to diagnose it (without secrets)?
- Can support tell "expired" from "wrong machine" from "server unreachable"?
- Is there a way to check the state without restarting things (a status command, a health endpoint, a dry-run)?

## 13. What the user sees
- Is the message true to the cause? Does it tell the user what to do next?
- One clear message, not a storm of toasts or retries.
- Is the failure recoverable by the user, or does it need support? Is that acceptable for this feature?
