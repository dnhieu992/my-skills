---
name: feature-audit
description: Audit a finished feature before it ships, even in a domain the user has no experience with. Reconstructs the spec the code actually implements, lists every hidden assumption (hardware, ordering, clock, network, other services, old data), researches the domain's known pitfalls, runs a pre-mortem from several perspectives, verifies risky assumptions with probe tests, and reports risks with scenarios and fix directions. Report only, no edits. Also has a learn mode that turns a real incident into a reusable lesson. Use after a big feature is done, or when the user types /feature-audit, says "làm xong feature", "audit feature", "quét spec", "rà rủi ro", "check lại feature trước khi ship", "what could go wrong". Use learn mode for "/feature-audit learn", "lưu bài học", "thêm case study", "rút kinh nghiệm sự cố này".
---

# Feature audit

Find the problems that tests and normal code review miss: **gaps between what the feature assumes and what the real world does.**

**Why this exists.** A license feature computed a machine fingerprint from "the first disk" a system library returned. It passed every test and review. On a real machine a USB stick listed first, the fingerprint changed, and the customer got locked out with "license not valid". No line was wrong. The feature rested on an unwritten assumption: *disk order is stable.* This skill hunts for that class of bug in any feature, including in domains nobody on the team has experience with.

**Modes.** `audit` (default): Steps 0–9 below. `learn`: the user had a real incident or found a bug the audit missed. Follow `references/learn.md` instead.

## Rules
- **Report only.** Don't edit, commit or push the user's code. Probe tests (Step 5) live outside the repo or are removed afterwards, and are listed in the report.
- **Evidence or UNKNOWN.** Every claim cites `file:line` you read, a command you ran, or a source you checked (docs, library source, issue URL). Can't confirm it? Mark it `UNKNOWN`, never "probably fine".
- **Respect the project's rules** (CLAUDE.md, memories, README) on where and how to run things. Never run destructive commands, migrations on real data, or anything on production or customer machines.
- **Concrete scenarios.** "If X happens, then Y, and the user sees Z", not "consider handling errors".
- **Depth over breadth.** A short list of real risks beats a long list of generic advice. Don't read every reference file; load what matches the feature.
- Write the report in the user's language. Keep identifiers as they are.

## Knowledge layers
Read in this order. Later layers are more specific and win when they conflict.
1. **Bundled** (this skill, generic): `references/failure-modes.md` (core checklist, always), `references/domains/*.md` (load by match), `references/case-studies.md` (grep by tag).
2. **User lessons** (private, survive skill updates): `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/feature-audit/lessons/*.md`, if present.
3. **Project lessons** (shared with the team): `.claude/feature-audit/lessons/*.md` in the target repo, if present.

Each lesson and case starts with a `Tags:` line. Grep the tags first and read only the matching entries.

## Step 0: Pin the target
1. Repo: the path the user gave, else the current working directory.
2. Diff: what the user named (branch, PR, commit range), else the current branch against its base (`git merge-base HEAD origin/<base>`; infer the base, ask only if ambiguous). Include uncommitted changes and say so.
3. Intended spec: PR description, ticket, spec or plan docs, commit messages.
4. Components and **boundaries**: group changed files by component; find what calls the changed code and what it calls (modules, services, sibling repos, CLIs, OS APIs, hardware, third-party libraries, external APIs). Grep sibling repos for changed endpoints, events, env vars, config keys and error codes.
5. **Tag the feature** with domains and topics (for example `licensing`, `hardware-id`, `ml-inference`, `migration`, `frontend-state`). These tags pick which domain files, cases and lessons to load. List which tags matched nothing in the knowledge layers: those areas need Step 3 research.

For a large diff, run independent searches in parallel (for example, an Explore subagent per boundary).

## Step 1: Spec as built
Write down what the code actually does: **promises** (inputs → outputs, states, side effects, what's persisted), **triggers** (user, cron, boot, event, retry), **failure behavior** per dependency ("not handled" is a valid answer). Compare with the intended spec; each mismatch or undefined behavior becomes a finding or an open question.

## Step 2: Assumption inventory (the core step, needs no prior experience)
For **every value the feature reads from outside its own code**, write the implicit assumption and try to break it:

| Source | Typical hidden assumption |
|---|---|
| Hardware / OS info (disks, NICs, serials, UUIDs, mounts, devices, GPU) | "Stable and identifies the machine" |
| **Order of lists** (OS listings, library results, DB without `ORDER BY`, `readdir`, glob, map keys) | "First or order is meaningful and stable" |
| Clock and time | "Right, monotonic, same timezone everywhere" |
| Network | "Same IP/hostname/interface; DNS and internet work" |
| Env vars, config, flags | "Set, valid, reloaded on change, same in every environment" |
| Files and paths | "Exist, writable, enough space, not removable or network-mounted" |
| Other services / external APIs | "Up, fast, same version, same error format, same limits" |
| Persisted data from older versions | "Has the new shape; migration ran exactly once" |
| User / client input | "Well-formed, reasonable size, one at a time" |
| Third-party library behavior | "Does what its name suggests on every platform and version" |
| Process lifecycle | "Starts once, in order, as this user, not restarted mid-operation" |

Record per assumption: **assumption**, **evidence** (`file:line`), **what breaks it** (a realistic event), **what happens then**, **likelihood in the real deployment**. When the feature depends on a library detail (ordering, defaults, platform behavior), read the library's source or docs; don't guess from the function name.

## Step 3: Domain research
1. Load `references/domains/<name>.md` for each matching tag (index below) and the matching cases and lessons.
2. For each tag that matched nothing, and for each core library or technology the feature leans on, **research what others already learned**:
   - Official docs: limits, guarantees, "notes", "caveats", platform differences.
   - The library's source for the specific behavior relied on.
   - Its issue tracker: search for the behavior plus "wrong", "unexpected", "changed", "not stable", "race".
   - If web search is available: "<technology> pitfalls", "<technology> production issues", "<domain> postmortem".
   Keep only items that apply to this feature, each with its source link. Turn them into assumptions or checklist questions and feed them back into Step 2.
3. If the domain has no file yet and the research found reusable questions, propose adding them as a new domain file or lesson in the report (don't write it during the audit).

**Domain index** (`references/domains/`):
| File | Load when the feature touches |
|---|---|
| `identity-and-licensing.md` | licenses, activation, machine fingerprints, device binding, trials, entitlements |
| `distributed-services.md` | calls between services, queues, events, retries, background jobs, caches |
| `frontend-and-clients.md` | web or mobile UI state, long-open tabs, offline, client caching, error display |
| `data-and-migrations.md` | schema or format changes, migrations, imports, backfills, serialization |
| `install-and-ops.md` | installers, upgrade scripts, containers, systemd, on-prem boxes, config rendering |
| `ml-inference.md` | model serving, video or camera pipelines, GPU, thresholds, alerts from detections |

## Step 4: Pre-mortem from several perspectives
Assume: *"Three months after release, this feature caused a serious incident."* Write the incident from each perspective in `references/perspectives.md` (operator at 3 a.m., attacker, confused end user, upgrader from the old version, the dependency's maintainer who changes behavior). Each gives a story: trigger → chain of events → what people saw → why nobody noticed earlier.

For a large feature, run the perspectives as parallel independent subagents (give each the spec from Step 1, the boundaries, and one perspective), then merge and deduplicate. For a small feature, do them yourself in one pass. Keep only stories you can tie to real code; drop the generic ones.

## Step 5: Verify risky assumptions with probes
For each **High or Critical** candidate from Steps 2–4, try to prove or disprove it instead of just reasoning:
- A throwaway test that feeds the boundary the breaking input (mock the library to return the USB disk first, freeze or jump the clock, make the dependency time out, run two requests at once, load old-format data).
- A read-only command against a safe environment the project's rules allow.

Put probes in a scratch directory or a temporary test file removed afterwards. Record each probe and its result. A confirmed probe upgrades the finding to "verified"; one that passes downgrades or drops it.

## Step 6: Existing checks
Find them in `package.json`, `Makefile`, `pyproject.toml`, CI configs. Run tests, lint, typecheck and build where allowed. If tests already fail on the base commit, the gate is "no new failure". Check whether any test exercises the risky assumptions; propose the missing ones.

## Step 7: Code and security review
Invoke a `code-review` skill on the diff if available (keep uncertain findings, marked as such), else do a focused correctness pass. If the diff touches auth, tokens, licensing, secrets, uploads, SQL or shell built from input, CORS, or root scripts, invoke a `security-review` skill if available, else review those paths yourself.

## Step 8: Core failure-mode checklist
Walk `references/failure-modes.md` for each component and boundary not already covered. List skipped categories in one line.

## Step 9: Report
1. **Spec as built**: 5–15 lines, including key assumptions.
2. **Spec gaps**: undefined behaviors, as questions for the user.
3. **Findings table**, most severe first:

```
| # | Severity | Status | Source | File:line | Problem | Scenario (trigger → effect → what the user sees) | Fix direction | Test to add |
```
- Severity: **Critical** (outage, data loss, security hole, user locked out), **High** (wrong for a common real case), **Medium** (edge case, confusing message, missing timeout), **Low** (cleanup, logging).
- Status: `verified` (probe confirmed), `evidence` (seen in code or docs), `uncertain`.
- Source: assumption / research:<link> / pre-mortem:<perspective> / test / code-review / security / failure-mode:<category>.
- Fix direction: approach and trade-off. Flag fixes that change behavior for existing users or data (for example, a new fingerprint formula invalidates issued licenses).
4. **Checks and probes run**, **skipped** (why), **UNKNOWN** items, **research sources**.
5. **Knowledge gaps**: tags with no domain file, and questions worth saving. Suggest `/feature-audit learn` once the issues are fixed or an incident happens.
6. End with: "Chưa sửa gì. Bạn muốn sửa mục nào?" (or the same in the user's language), then wait.
