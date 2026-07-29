#!/usr/bin/env python3
"""Validate the repository layout and installable Codex skill."""

import json
import re
import stat
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List

import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "research-block-scaled-ptq"
SKILL_ROOT = REPO_ROOT / "skills" / SKILL_NAME
ALLOWED_FRONTMATTER_KEYS = {"name", "description"}
REQUIRED_INTERFACE_KEYS = {"display_name", "short_description", "default_prompt"}
RESOURCE_REFERENCE_PATTERN = re.compile(
    r"`((?:assets|references|scripts)/[A-Za-z0-9_./-]+)`"
)


def read_yaml_frontmatter(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if not match:
        raise ValueError("%s has invalid or missing YAML frontmatter" % path)
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("%s frontmatter must be a mapping" % path)
    return data


def require_files(paths: Iterable[Path], errors: List[str]) -> None:
    for path in paths:
        if not path.is_file():
            errors.append("missing required file: %s" % path.relative_to(REPO_ROOT))


def validate_skill_metadata(errors: List[str]) -> None:
    skill_md = SKILL_ROOT / "SKILL.md"
    try:
        frontmatter = read_yaml_frontmatter(skill_md)
    except (OSError, ValueError, yaml.YAMLError) as error:
        errors.append(str(error))
        return

    keys = set(frontmatter)
    if keys != ALLOWED_FRONTMATTER_KEYS:
        errors.append(
            "SKILL.md frontmatter keys must be exactly: %s"
            % ", ".join(sorted(ALLOWED_FRONTMATTER_KEYS))
        )
    if frontmatter.get("name") != SKILL_NAME:
        errors.append("SKILL.md name must match its directory name")
    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append("SKILL.md requires a non-empty description")
    elif len(description) > 1024:
        errors.append("SKILL.md description exceeds 1024 characters")


def validate_agent_metadata(errors: List[str]) -> None:
    path = SKILL_ROOT / "agents" / "openai.yaml"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        errors.append("could not parse agents/openai.yaml: %s" % error)
        return
    interface = data.get("interface") if isinstance(data, dict) else None
    if not isinstance(interface, dict):
        errors.append("agents/openai.yaml requires an interface mapping")
        return
    missing = REQUIRED_INTERFACE_KEYS - set(interface)
    if missing:
        errors.append("agents/openai.yaml is missing: %s" % ", ".join(sorted(missing)))
    for key in REQUIRED_INTERFACE_KEYS:
        if key in interface and not isinstance(interface[key], str):
            errors.append("agents/openai.yaml interface.%s must be a string" % key)
    short_description = interface.get("short_description", "")
    if isinstance(short_description, str) and not 25 <= len(short_description) <= 64:
        errors.append("interface.short_description must contain 25-64 characters")
    default_prompt = interface.get("default_prompt", "")
    if isinstance(default_prompt, str) and "$" + SKILL_NAME not in default_prompt:
        errors.append("interface.default_prompt must mention $%s" % SKILL_NAME)


def validate_resources(errors: List[str]) -> None:
    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    for relative in sorted(set(RESOURCE_REFERENCE_PATTERN.findall(skill_text))):
        if not (SKILL_ROOT / relative).is_file():
            errors.append("SKILL.md references a missing resource: %s" % relative)

    forbidden = ["README.md", "INSTALLATION_GUIDE.md", "QUICK_REFERENCE.md", "CHANGELOG.md"]
    for name in forbidden:
        if (SKILL_ROOT / name).exists():
            errors.append("auxiliary repository documentation is inside the skill: %s" % name)

    for script in sorted((SKILL_ROOT / "scripts").glob("*.py")):
        if not script.stat().st_mode & stat.S_IXUSR:
            errors.append("script is not executable: %s" % script.relative_to(REPO_ROOT))

    template = SKILL_ROOT / "assets" / "experiment-manifest-template.json"
    try:
        parsed = json.loads(template.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append("experiment manifest template is invalid JSON: %s" % error)
    else:
        if not isinstance(parsed, dict):
            errors.append("experiment manifest template root must be an object")


def validate_text_quality(errors: List[str]) -> None:
    for path in SKILL_ROOT.rglob("*"):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="ascii")
        except UnicodeDecodeError:
            errors.append("skill file is not ASCII: %s" % path.relative_to(REPO_ROOT))
            continue
        if path.name != "experiment-manifest-template.json" and "TODO" in text:
            errors.append("unresolved TODO outside the manifest template: %s" % path.relative_to(REPO_ROOT))


def main() -> int:
    errors: List[str] = []
    require_files(
        [
            REPO_ROOT / "README.md",
            REPO_ROOT / "requirements-dev.txt",
            REPO_ROOT / ".github" / "workflows" / "validate.yml",
            SKILL_ROOT / "SKILL.md",
            SKILL_ROOT / "agents" / "openai.yaml",
            SKILL_ROOT / "assets" / "research-brief-template.md",
            SKILL_ROOT / "assets" / "experiment-manifest-template.json",
            SKILL_ROOT / "assets" / "report-template.md",
        ],
        errors,
    )
    if not errors:
        validate_skill_metadata(errors)
        validate_agent_metadata(errors)
        validate_resources(errors)
        validate_text_quality(errors)

    if errors:
        print("repository validation failed with %d issue(s):" % len(errors), file=sys.stderr)
        for error in sorted(set(errors)):
            print("- " + error, file=sys.stderr)
        return 1
    print("repository validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
