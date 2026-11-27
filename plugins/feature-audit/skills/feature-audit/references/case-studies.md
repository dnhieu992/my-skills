# Case studies

Real bugs of the kind this skill hunts for. None was a typo; each was an unwritten assumption or a gap between components. Use them to calibrate what a good finding looks like.

## 1. USB stick changes the machine fingerprint
**Feature:** on-prem license bound to the machine. Fingerprint = hash of CPU model, core count, system UUID, board serial, and `diskLayout()[0].serialNum`.
**Hidden assumption:** the first disk in the list is the system disk and never changes.
**What broke it:** the library keeps the OS listing order (`lsblk`). USB and SATA devices (`sdX`) list before NVMe (`nvme0n1`). Plugging in a USB stick to copy files made the stick `disk[0]`.
**Effect:** fingerprint changed → "License is not valid for this host machine" → product locked. A request code generated while the stick was plugged in was bound to the stick, so a "fix" made it worse once the stick was removed. Restarting the license service to investigate made it crash-loop, and the supervisor gave up.
**What the user saw:** "License expired or not activated", a misleading message for a license that was valid for another year.
**Fix direction:** pick the disk by an explicit rule (skip `interfaceType === 'USB'` and removable devices, fall back deterministically) while keeping the same hash, so machines licensed without a USB keep their ID. Add a test with a USB disk listed first. Remaining risk: an added internal disk can still change the selection.
**Questions that would have caught it:** "Is the order of this list guaranteed?" "What hardware change makes this value change?" "What does the user see when the fingerprint doesn't match?"

## 2. Boot order between two services
**Feature:** service A checks the license with service B at startup.
**Hidden assumption:** B is up before A.
**What broke it:** after a reboot A started first, marked itself unlicensed, and didn't recheck for a long time because of its client's reconnect backoff.
**Fix direction:** retry with a bounded backoff, recheck periodically, and don't block health checks on the first call.

## 3. Error rewritten across a boundary
**Feature:** a gateway forwards calls to a user service that returns 503 `Unlicensed` when unlicensed.
**Hidden assumption:** any upstream failure is an auth failure.
**What broke it:** the gateway mapped the 503 to 401, so the frontend logged users out instead of showing the license screen.
**Fix direction:** pass the status and a machine-readable reason through; have the frontend branch on the reason.

## 4. Stale state in a long-open tab
**Feature:** the frontend shows a "license expired" overlay when an API call fails with a license error.
**Hidden assumption:** the overlay state is refreshed.
**What broke it:** after the license was fixed, open tabs kept the overlay until a manual reload.
**Fix direction:** poll or retry the license status while the overlay is shown, and clear it on success.

## 5. Fail-open forever
**Feature:** a service caches "licensed = true" from the license server.
**Hidden assumption:** the license server keeps running.
**What broke it:** stopping the license server left the service licensed indefinitely.
**Fix direction:** cache with a TTL and a grace period, then fail closed with a clear message.

## 6. Installer overwrites a kept value
**Feature:** an install script renders env files from a template.
**Hidden assumption:** rendering is only done on fresh installs.
**What broke it:** a re-run on an existing box re-rendered the file and dropped a public key line that had been added by hand, breaking license verification.
**Fix direction:** merge instead of overwriting, or keep site-specific values in a separate file the installer never touches; make re-runs idempotent.
