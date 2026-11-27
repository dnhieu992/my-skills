# Learn mode

Use when a real incident happened, or a bug slipped past an audit. Goal: make the next audit catch this **class** of bug, not just this bug.

## 1. Gather the facts
From the conversation, the fix commit, logs and the user: symptom, root cause, the trigger, what users saw, how it was found, the fix and what it still doesn't cover. Ask the user for missing facts. Don't invent them.

## 2. Find the hidden assumption
State it in one sentence: *"The code assumed ___, but ___ makes it false."* Then decide why the audit missed it:
- **No question covered it** → add a general question.
- **A question existed but wasn't asked** for this kind of feature → the domain or tag mapping is wrong; fix the tags or the domain index.
- **The question was asked but answered wrongly** (for example, guessed a library's behavior) → add a "verify with source or a probe" note to that question.

## 3. Generalize
Write the lesson so it applies beyond this codebase. Bad: "disk[0] in getHostId breaks on the customer's server". Good: "Selecting 'the first' item from an OS or library listing (disks, NICs, files) is unstable; removable devices can sort first. Select by an explicit rule and test with the removable item listed first."

## 4. Write it to the right layer
Ask the user which layer, and suggest one:
- **Project lesson** (the team should know; may mention internal names): `.claude/feature-audit/lessons/<topic>.md` in the repo.
- **User lesson** (private, any project, survives skill updates): `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/feature-audit/lessons/<topic>.md`.
- **Bundled** (generic, for everyone who installs the skill): only if the user maintains this skill's source repo. Edit the source repo, never the installed plugin cache (updates overwrite the cache). Anonymize fully: no company, customer, host, IP, serial or person names. Bump the plugin version.

Never save secrets, credentials or customer data in any layer.

## 5. Entry format
Append to the topic file (create it if missing). One entry:

```markdown
## <short title>
Tags: <domain>, <topic>, <topic>
Assumption: <what the code assumed>
Broken by: <the realistic event>
Effect: <what happened and what users saw>
Ask: <the general question that would have caught it>
Verify: <how to prove it: probe test, source to read, command>
Fix direction: <approach and trade-off>
Source: <incident date, commit or link if allowed in this layer>
```

If the lesson is a general question that fits a bundled domain file, also propose adding the `Ask` line to that domain file (bundled layer rules apply).

## 6. Confirm
Show the user the entry and where it was written. Don't commit unless asked.
