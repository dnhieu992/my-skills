#!/usr/bin/env python3
"""Scaffold a new skill as its own plugin and register it in marketplace.json.

Usage: python3 scripts/new-skill.py <skill-name> "<description>"
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = "dnhieu992"

def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    name, desc = sys.argv[1], sys.argv[2]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        sys.exit("skill name must be lowercase kebab-case, e.g. review-sql")

    plugin_dir = ROOT / "plugins" / name
    if plugin_dir.exists():
        sys.exit(f"{plugin_dir} already exists")

    (plugin_dir / ".claude-plugin").mkdir(parents=True)
    (plugin_dir / "skills" / name).mkdir(parents=True)

    (plugin_dir / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": name, "version": "0.1.0", "description": desc,
        "author": {"name": OWNER},
    }, indent=2, ensure_ascii=False) + "\n")

    (plugin_dir / "skills" / name / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {desc}\n---\n\n# {name}\n\nTODO: write the workflow.\n"
    )

    mp_path = ROOT / ".claude-plugin" / "marketplace.json"
    mp = json.loads(mp_path.read_text())
    mp["plugins"].append({"name": name, "source": f"./plugins/{name}", "description": desc})
    mp["plugins"].sort(key=lambda p: p["name"])
    mp_path.write_text(json.dumps(mp, indent=2, ensure_ascii=False) + "\n")

    print(f"Created plugins/{name}/skills/{name}/SKILL.md and registered it in marketplace.json")

if __name__ == "__main__":
    main()
