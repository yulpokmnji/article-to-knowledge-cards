#!/usr/bin/env python3
"""Validate the make-knowledge-cards skill structure.

Checks:
  - skills/make-knowledge-cards/SKILL.md exists with valid frontmatter
    (name + description) and that `name` matches the folder name.
  - skills/make-knowledge-cards/agents/openai.yaml exists, is valid YAML,
    and its `name`/`description`/`instructions` are present.
  - name consistency between SKILL.md and openai.yaml.

Uses only the Python standard library (no PyYAML required).
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.join(ROOT, "skills", "make-knowledge-cards")
SKILL_MD = os.path.join(SKILL_DIR, "SKILL.md")
OPENAI_YAML = os.path.join(SKILL_DIR, "agents", "openai.yaml")
EXPECTED_NAME = "make-knowledge-cards"

errors = []
warnings = []


def load_skill_frontmatter(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    if not text.startswith("---"):
        return None, "SKILL.md must start with a `---` frontmatter block."

    end = text.find("\n---", 3)
    if end == -1:
        return None, "SKILL.md frontmatter block is not closed with `---`."

    fm = text[3:end].strip()
    data = {}
    for line in fm.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip()
    return data, None


def parse_simple_yaml(path):
    """Parse the small subset of YAML used by agents/openai.yaml.

    Handles `key: value` and `key: |` block scalars. Falls back to a
    line-based parse so the script has no external dependencies.
    """
    try:
        import yaml  # type: ignore

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if data is None:
            return None, "openai.yaml is empty."
        return data, None
    except ImportError:
        pass
    except Exception as e:  # noqa: BLE001
        return None, "openai.yaml is not valid YAML: %s" % e

    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    data = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key = m.group(1)
        value = m.group(2).strip()
        if value == "|" or value == "|-" or value == ">":
            block_lines = []
            i += 1
            while i < len(lines) and (not lines[i] or lines[i][0] in (" ", "\t")):
                block_lines.append(lines[i])
                i += 1
            # strip the common indentation of the block
            body = "\n".join(block_lines)
            stripped = []
            for bl in block_lines:
                stripped.append(re.sub(r"^\s{2}", "", bl))
            data[key] = "\n".join(stripped).strip("\n")
            continue
        data[key] = value.strip('"').strip("'")
        i += 1

    return data, None


def check(condition, message):
    if condition:
        print("  PASS  %s" % message)
    else:
        errors.append(message)
        print("  FAIL  %s" % message)


def main():
    print("Validating skill: %s\n" % EXPECTED_NAME)

    # --- SKILL.md ---
    print("[1] SKILL.md")
    if not os.path.isfile(SKILL_MD):
        errors.append("SKILL.md not found at %s" % SKILL_MD)
        print("  FAIL  %s" % errors[-1])
    else:
        check(True, "SKILL.md exists")
        data, err = load_skill_frontmatter(SKILL_MD)
        if err:
            errors.append(err)
            print("  FAIL  %s" % err)
        else:
            check("name" in data and data["name"] == EXPECTED_NAME,
                  "frontmatter `name` == %r" % EXPECTED_NAME)
            check("description" in data and len(data["description"]) > 0,
                  "frontmatter `description` is non-empty")
            if "description" in data:
                desc = data["description"]
                for kw in ("知识卡片", "卡片"):
                    if kw in desc:
                        check(True, "description mentions %r" % kw)
                        break
                else:
                    warnings.append("description may be missing trigger keywords")

    # --- agents/openai.yaml ---
    print("\n[2] agents/openai.yaml")
    if not os.path.isfile(OPENAI_YAML):
        errors.append("agents/openai.yaml not found at %s" % OPENAI_YAML)
        print("  FAIL  %s" % errors[-1])
    else:
        check(True, "agents/openai.yaml exists")
        data, err = parse_simple_yaml(OPENAI_YAML)
        if err:
            errors.append(err)
            print("  FAIL  %s" % err)
        else:
            check(data.get("name") == EXPECTED_NAME,
                  "`name` == %r" % EXPECTED_NAME)
            check(isinstance(data.get("description"), str) and len(data["description"]) > 0,
                  "`description` is a non-empty string")
            check(isinstance(data.get("instructions"), str) and len(data["instructions"]) > 0,
                  "`instructions` is a non-empty string")

    # --- consistency ---
    print("\n[3] Consistency")
    skill_data, _ = load_skill_frontmatter(SKILL_MD) if os.path.isfile(SKILL_MD) else (None, None)
    openai_data, _ = parse_simple_yaml(OPENAI_YAML) if os.path.isfile(OPENAI_YAML) else (None, None)
    if skill_data and openai_data:
        check(skill_data.get("name") == openai_data.get("name"),
              "name matches between SKILL.md and openai.yaml")
        check(skill_data.get("description") == openai_data.get("description"),
              "description matches between SKILL.md and openai.yaml")

    print()
    for w in warnings:
        print("WARN   %s" % w)
    print()

    if errors:
        print("RESULT: FAIL (%d error%s)" % (len(errors), "" if len(errors) == 1 else "s"))
        sys.exit(1)
    print("RESULT: PASS")
    sys.exit(0)


if __name__ == "__main__":
    main()
