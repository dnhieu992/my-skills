# Domain: install and ops

Tags: installer, upgrade, on-prem, docker, compose, systemd, config-rendering, env-file, deploy

## Installers and upgrades
- Re-running the installer on an existing box: idempotent? Does it overwrite generated secrets, hand-edited config, keys or licenses?
- Does it detect "already installed" and then skip updating the part that actually changed?
- Interrupted install or upgrade: can it resume, or is the box half-upgraded?
- Skipped versions: upgrading from two releases back still works?
- Downloads: pinned versions or checksums, or "latest" that changes under you? What if the download host is unreachable?

## Config and env
- Is a changed env file picked up? (Docker Compose reloads `env_file` only on recreate; systemd needs `daemon-reload` for unit changes.)
- Templates rendered from scratch drop lines added by hand. Is site-specific config kept in a separate file?
- Missing or malformed config: fail at startup with a clear message, or run with a silent default?

## Services and supervisors
- systemd `Restart=` with start limits: after N quick failures the unit stays `failed` and needs `reset-failed`. Does anything alert on that?
- Container restart policies vs crash loops; health checks that kill a slow-starting service.
- Run as which user? Do file permissions and hardware access still work for that user?

## The box itself
- Disk full (logs, recordings, images, Docker layers): which component fails first and how loudly?
- Reboot: everything comes back in a working order without manual steps?
- Clock: is NTP configured? What depends on the clock being right?
- Removable media and extra disks: do mounts, device names (`sda` vs `nvme0n1`) or identity change?
- Network changes: new IP, DHCP lease, Wi-Fi instead of ethernet, no internet on an air-gapped site.

## Operability
- How does support check status without restarting things? Is there a status command or health endpoint per component?
- Logs: where, rotated, in which timezone? Is the key cause logged in one greppable line?
- Backups before risky operations, and a documented rollback?
