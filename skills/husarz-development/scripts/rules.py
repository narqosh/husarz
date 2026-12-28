"""Resolve the Husarz rule catalog for a new plan."""

import argparse
from pathlib import Path
import re
import subprocess
import sys


RULE = re.compile(r"- `([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*)` — (.+)")
SKILL = Path(__file__).resolve().parents[1]
STARTER = """# Project rule overrides

<!-- This file contains this repository's overrides for Husarz rules. -->
<!-- Add one rule per line. An existing ID overrides a default. A new ID adds a rule. -->
<!-- Example override: - `DOC-CURRENT` — Include a runnable example in the README. -->
<!-- Example disable: - `CS-ASYNC` — off -->
"""


def apply_rules(catalog, path, *, project=False):
    seen = set()
    try:
        contents = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        line = error.object[:error.start].count(b"\n") + 1
        raise ValueError(f"{path}:{line}: expected UTF-8 text") from error
    for number, line in enumerate(contents.splitlines(), start=1):
        line = line.strip()
        if not line or re.match(r"^#{1,6} ", line):
            continue
        if line.startswith("<!--") and line.endswith("-->"):
            continue
        entry = RULE.fullmatch(line)
        location = f"{path}:{number}"
        if not entry:
            raise ValueError(f"{location}: expected '- `RULE-ID` — rule text'")
        key, value = entry.groups()
        value = value.strip()
        if key in seen or (not project and key in catalog):
            raise ValueError(f"{location}: duplicate rule {key}")
        seen.add(key)
        if value == "off":
            if not project or key not in catalog:
                raise ValueError(f"{location}: cannot disable unknown or default rule {key}")
            del catalog[key]
        else:
            catalog[key] = value
    return seen


def ignore_husarz_directory(repo):
    path = repo / ".gitignore"
    if path.is_symlink():
        raise ValueError(f"{path}: Git requires a regular ignore file")
    try:
        contents = path.read_bytes()
    except FileNotFoundError:
        contents = b""
    rule = b"/.husarz/"
    lines = contents.splitlines()
    if lines and lines[-1] == rule:
        return
    if rule in lines:
        check = subprocess.run(["git", "check-ignore", "--no-index", "-q", "--", ".husarz/"], cwd=repo)
        if check.returncode == 0:
            return
        if check.returncode != 1:
            raise ValueError(f"{path}: could not check the existing Husarz ignore rule")
    newline = b"\r\n" if b"\r\n" in contents else b"\n"
    separator = newline if contents and not contents.endswith(b"\n") else b""
    with path.open("ab") as entry:
        entry.write(separator + rule + newline)


def initialize_overrides(path):
    if path.exists():
        return
    path.parent.mkdir(exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as entry:
            entry.write(STARTER)
    except FileExistsError:
        return
    print(f"Created {path} for project rule overrides.", file=sys.stderr)


def resolve(repo, *, dotnet=False, read_only=False):
    references = SKILL / "references"
    catalog = {}
    global_ids = apply_rules(catalog, references / "global-rules.md")
    clean_code_ids = apply_rules(catalog, references / "clean-code-rules.md")
    dotnet_ids = apply_rules(catalog, references / "dotnet-rules.md")
    project_file = repo / ".husarz" / "rule-overrides.md"
    if not read_only:
        ignore_husarz_directory(repo)
        initialize_overrides(project_file)
    try:
        project_ids = apply_rules(catalog, project_file, project=True)
    except FileNotFoundError:
        if not read_only or project_file.is_symlink():
            raise
        project_ids = set()
    groups = {"Global rules": global_ids, "Clean code rules": clean_code_ids}
    if dotnet:
        groups[".NET rules"] = dotnet_ids
    groups["Project rules"] = project_ids - global_ids - clean_code_ids - dotnet_ids
    return {
        heading: {key: value for key, value in catalog.items() if key in ids}
        for heading, ids in groups.items()
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="project repository root")
    parser.add_argument("--dotnet", action="store_true", help="include rules for .NET work")
    parser.add_argument("--read-only", action="store_true", help="read rules without creating project files")
    args = parser.parse_args()
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        for heading, rules in resolve(args.repo, dotnet=args.dotnet, read_only=args.read_only).items():
            if rules:
                print(f"## {heading}\n")
                for key, value in rules.items():
                    print(f"- `{key}` — {value}")
                print()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
