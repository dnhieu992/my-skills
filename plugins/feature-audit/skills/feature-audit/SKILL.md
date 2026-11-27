---
name: feature-audit
description: Audit a finished feature before it ships. Reconstructs the spec the code actually implements, lists every hidden assumption (hardware, OS, clock, network, ordering, other services, old data), runs a failure-mode checklist, and reports risks with concrete scenarios and fix directions. Report only, no edits. Use after a big feature is done, especially vibe-coded ones, or when the user types /feature-audit or says "làm xong feature", "audit feature", "quét spec", "rà rủi ro", "check lại feature trước khi ship", "what could go wrong with this".
---

# Feature audit

Find the problems that tests and normal code review miss: **gaps between what the feature assumes and what the real world does.**

**Why this exists.** A license feature computed a machine fingerprint from "the first disk" a system library returned. It passed every test and review. On a real machine, plugging in a USB stick put the stick first in the list, so the fingerprint changed and the customer got locked out with "license not valid". The code was not wrong line by line. It was built on an assumption nobody wrote down: *disk order is stable.* This skill hunts for that class of bug in any feature. More cases are in `references/case-studies.md`.

## Rules
- **Report only.** Do not edit, commit or push. End by asking which items to fix.
- **Evidence or UNKNOWN.** Every claim cites `file:line` you actually read, a command you ran, or library docs/source you checked. If you can't confirm something, mark it `UNKNOWN`, never "probably fine".
- **Respect the project's rules** (CLAUDE.md, memories, README) on where and how to run tests. Never run destructive commands, migrations against real data, or anything on production or customer machines.
- **Concrete scenarios, not vague warnings.** "If X happens, then Y, and the user sees Z" beats "consider handling errors".
- **No false alarms to pad the list.** A short report of real risks beats a long one of generic advice. Say when an area was checked and is fine.
- Write the report in the user's language. Keep code identifiers as they are.

## Step 0: Pin the target
1. Repo: the path the user gave, else the current working directory.
2. Diff: what the user named (branch, PR, commit range). Otherwise the current branch against its base (`git merge-base HEAD origin/<base>`; infer the base from branch tracking or the default branch, ask only if it's ambiguous). Include uncommitted changes and say so.
3. Gather intent: PR description, linked ticket, spec or plan docs in the repo (`docs/`, `plans/`, `*.md` touched by the diff), commit messages. This is the **intended spec**.
4. List the changed files grouped by component (service, module, package, script, UI). Then find the **boundaries**: who calls the changed code and what it calls (other modules, services, repos, CLIs, OS APIs, hardware, third-party libraries). Grep sibling repos for changed endpoints, events, env vars, config keys and error codes. Risks live at boundaries.

For a large diff, run independent searches in parallel (for example, with an Explore subagent per boundary).

## Step 1: Reconstruct the spec as built
Read the code and write down what it actually does, in plain statements:
- **Promises:** inputs → outputs, states and transitions, side effects (files, DB rows, messages, network calls), what's persisted and where.
- **Triggers:** who or what starts each behavior (user action, cron, boot, event, retry).
- **Failure behavior:** what it does when each dependency fails. "Not handled" is a valid answer.

Then compare with the intended spec from Step 0. Each mismatch, and each behavior the intended spec never mentions, becomes a finding or an open question.

## Step 2: Assumption inventory (the core step)
For **every value the feature reads from outside its own code**, write the implicit assumption and try to break it. Sources to sweep:

| Source | Typical hidden assumption |
|---|---|
| Hardware / OS info (disks, NICs, CPU, serials, UUIDs, mounts, devices) | "This value is stable and identifies the machine" |
| **Order of lists** from OS, library, DB or API (no `ORDER BY`, `readdir`, `diskLayout()`, `Object.keys`, glob) | "The first or the order is meaningful and stable" |
| Clock and time | "Clock is right, monotonic, same timezone everywhere" |
| Network | "Same IP/hostname/interface; DNS resolves; internet is reachable" |
| Env vars, config files, flags | "It's set, valid, reloaded when changed, same in every environment" |
| Files and paths | "Exists, writable, same path, enough disk, not on a removable or network drive" |
| Other services / APIs | "Up, fast, same version, same error format" |
| Persisted data from older versions | "Has the new shape; migration already ran exactly once" |
| User / client input | "Well-formed, reasonable size, one request at a time" |
| Third-party library behavior | "Does what its name suggests on every platform" (read its source or docs when the feature depends on a detail) |
| Process lifecycle | "Starts once, in this order, runs as this user, isn't restarted mid-operation" |

For each assumption record: **the assumption**, **evidence** (`file:line`), **what breaks it** (a realistic event: USB plugged in, disk added, reboot, NTP jump, container recreate, upgrade from v1, two tabs, dependency restart…), **what happens then**, and **how likely** it is in the real deployment. Spend most of your effort here. Assumptions that hold stay out of the report unless the user would reasonably worry about them.

## Step 3: Run the checks the repo already has
Find them in `package.json` scripts, `Makefile`, `pyproject.toml`, CI configs. Run unit tests, lint, typecheck and build where the project's rules allow. If tests already fail on the base commit, the gate is **no new failure**. Record the commands and results. If you can't run them safely, say why and skip.

Also check **whether any test exercises the assumptions from Step 2**. A missing test for a likely-to-break assumption is itself a finding, so propose the test (for example, "fixture where the USB disk is listed before the NVMe disk").

## Step 4: Code and security review
- If a `code-review` skill is available, invoke it on the target diff and keep its findings, marking uncertain ones as uncertain. Otherwise do a focused correctness pass yourself.
- If the diff touches auth, tokens, licensing, secrets, file upload or download, SQL or shell built from input, CORS, or scripts that run as root, invoke a `security-review` skill if available, or review those paths yourself. Otherwise note "security: no sensitive change".

## Step 5: Failure-mode checklist
Walk `references/failure-modes.md` for each changed component and each boundary. Answer with evidence. Skip categories that clearly don't apply, but list them as skipped in one line.

## Step 6: Report
Structure:

1. **Spec as built.** 5 to 15 lines: what the feature does, its boundaries, and its key assumptions.
2. **Spec gaps.** Behaviors the intended spec doesn't define (questions for the user, for example "What should happen when the license server is down at boot?").
3. **Findings table**, most severe first:

```
| # | Severity | Source | File:line | Problem | Scenario (trigger → effect → what the user sees) | Fix direction | Test to add |
```

- Severity: **Critical** (outage, data loss, security hole, user locked out), **High** (wrong for a common real-world case), **Medium** (edge case, confusing message, missing timeout or retry), **Low** (cleanup, logging).
- Source: assumption / spec-gap / test / lint / code-review / security / failure-mode:<category>.
- Fix direction: the approach and its trade-off, not a full patch. Mention when a fix changes behavior for existing users or data (for example, changing a fingerprint formula invalidates existing licenses).

4. **Checks run** (commands and results), **skipped** (and why), **UNKNOWN** items.
5. End with: "Chưa sửa gì. Bạn muốn sửa mục nào?" (or the same in the user's language), then wait.
