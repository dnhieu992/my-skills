# my-skills

A Claude Code plugin marketplace (`dnhieu992-skills`). One plugin per skill so others can install skills individually.

## Adding or changing a skill
- Scaffold with `python3 scripts/new-skill.py <kebab-name> "<description>"`; don't hand-create the folders.
- `description` decides when Claude triggers the skill: state what it does AND when to use it, with trigger phrases.
- Bump `version` in the plugin's `plugin.json` whenever its skill changes, so installs pick up the update.
- Keep the skills table in README.md in sync.
- Run `claude plugin validate .` before committing.
- Never put personal data, secrets, or company-specific info in a skill — this repo is public.

## Git
Personal GitHub account: remote `git@github.com-personal:dnhieu992/my-skills.git`, author dnhieu992 (set in local git config).
Commit messages: no `Co-Authored-By: Claude` trailer (or any Claude attribution) — the owner asked for this.
