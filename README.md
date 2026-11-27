# my-skills

Claude Code skills I define while working. Each skill is packaged as its own plugin, so you can install only the ones you need.

## Install

One step (Claude Code 2.1.275+):

```
/plugin install <skill-name> --marketplace dnhieu992/my-skills
```

Or add the marketplace once, then install by name:

```
/plugin marketplace add dnhieu992/my-skills
/plugin install <skill-name>@dnhieu992-skills
```

Or run `/plugin` and pick from the list. Update later with `/plugin marketplace update dnhieu992-skills`.

## Skills

| Skill | What it does |
|---|---|
| `feature-audit` | Run after finishing a big feature, even in a domain you're new to: rebuilds the spec from the code, lists hidden assumptions, researches the domain's known pitfalls, runs a multi-perspective pre-mortem, verifies risks with probe tests, and reports risks + fix directions (report only). `/feature-audit learn` turns a real incident into a lesson for next time. |

Example:

```
/plugin install feature-audit --marketplace dnhieu992/my-skills
```

## Adding a skill

```
python3 scripts/new-skill.py review-sql "Review SQL for performance and safety. Use when ..."
```

This creates `plugins/<name>/` (plugin.json + `skills/<name>/SKILL.md`) and registers it in `.claude-plugin/marketplace.json`. Write the workflow in `SKILL.md`, add a row to the table above, then validate:

```
claude plugin validate .
```

## Layout

```
.claude-plugin/marketplace.json   # lists every plugin
plugins/<name>/
  .claude-plugin/plugin.json
  skills/<name>/SKILL.md          # plus optional references/, scripts/
scripts/new-skill.py              # scaffolds a new skill
```

## License

MIT
