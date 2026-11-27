# Case studies

Real bugs of the kind this skill hunts for. None was a typo; each was an unwritten assumption or a gap between components. Grep the `Tags:` lines and read only matching entries. Same format as lessons (`learn.md`).

## USB stick changes the machine fingerprint
Tags: licensing, hardware-id, ordering, removable-media, install-and-ops
Assumption: the first disk returned by the system-info library (`diskLayout()[0]`) is the system disk and never changes.
Broken by: plugging in a USB stick to copy files. The library keeps `lsblk` order, and `sdX` devices list before `nvme0n1`, so the stick became disk 0.
Effect: fingerprint changed → "License is not valid for this host machine" → product locked, shown as "License expired or not activated" for a license valid another year. A request code made with the stick in was bound to the stick. Restarting the license service to investigate made it crash-loop until the supervisor gave up.
Ask: Is the order of this list guaranteed? Which hardware event changes this value? What does the user see when it doesn't match?
Verify: mock the library to return a USB disk first; read the library source for how it orders and filters devices.
Fix direction: pick the disk by an explicit rule (skip USB and removable, deterministic fallback) and keep the same hash so existing licenses still match; pin a real known ID in a test with and without the USB. Remaining risk: an added internal disk.

## Boot order between two services
Tags: distributed-services, boot-order, licensing, retry
Assumption: the license service is up before the service that asks it.
Broken by: a reboot where the asking service started first.
Effect: it marked itself unlicensed and stayed so for minutes because its client's reconnect backoff kept failing after the license service was back.
Ask: If this starts before its dependency, does it recover on its own, and how fast?
Verify: start the services in reverse order in a test environment; measure recovery time.
Fix direction: bounded retry with backoff, periodic recheck, don't block health checks on the first call.

## Error rewritten across a boundary
Tags: distributed-services, error-mapping, frontend-and-clients
Assumption: any upstream failure means the user isn't authorized.
Broken by: the user service returning 503 `Unlicensed`; the gateway mapped it to 401.
Effect: the frontend logged users out instead of showing the license screen; users and support chased the wrong cause.
Ask: Trace each error from origin to the end user; is any status or reason rewritten?
Verify: force the upstream error in a test and assert what the client receives.
Fix direction: pass the status and a machine-readable reason through; have the client branch on the reason.

## Stale overlay in a long-open tab
Tags: frontend-and-clients, ui-state, staleness, licensing
Assumption: the "license expired" overlay state refreshes by itself.
Broken by: fixing the license while users had tabs open.
Effect: open tabs kept the overlay until a manual reload.
Ask: After the backend recovers, does the UI recover without a reload?
Verify: trigger the error, fix the backend, watch an open tab.
Fix direction: poll or retry status while the overlay is shown; clear on success.

## Licensed forever after the license service stops
Tags: licensing, distributed-services, cache, fail-open
Assumption: the license service keeps running, so a cached "licensed = true" is always fresh.
Broken by: stopping the license service.
Effect: the product stayed licensed indefinitely.
Ask: Does a cached decision expire? Is fail-open vs fail-closed a deliberate choice?
Verify: stop the dependency and watch the cached state over time.
Fix direction: cache with a TTL and a grace period, then fail closed with a clear message.

## Installer re-render drops a hand-added key
Tags: install-and-ops, config-rendering, upgrade, licensing
Assumption: config files are rendered only on fresh installs.
Broken by: re-running the installer on an existing box.
Effect: the env file was rebuilt from the template, dropping a public-key line added by hand; license verification failed.
Ask: Is re-running the installer idempotent? Does it overwrite anything site-specific?
Verify: run the installer twice on a test box with a hand-edited config and diff the result.
Fix direction: merge instead of overwrite, or keep site values in a separate file the installer never touches.
