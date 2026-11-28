#!/usr/bin/env python3
"""Lint the secure-by-design skill content. Exit 1 on any problem."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "secure-by-design"
DOMAINS = {
    "api-backend.md": "API",
    "frontend-web.md": "WEB",
    "mobile.md": "MOB",
    "infra-cicd.md": "INF",
}
COMPLIANCE = ("mapping.md", "rgpd.md", "pci-dss.md", "iso27001-soc2.md")
FIELDS = ("**Rule:**", "**Avoid:**", "**Do:**", "**Verify:**")
HEADING = re.compile(r"^### ([A-Z]{3}-\d{2}) — \S.*$")
MAX_SKILL_LINES = 200
MAX_DOMAIN_LINES = 400
MIN_RULES, MAX_RULES = 10, 20


def lint():
    errors = []

    skill = SKILL / "SKILL.md"
    if not skill.exists():
        errors.append("SKILL.md: missing")
    else:
        count = len(skill.read_text().splitlines())
        if count > MAX_SKILL_LINES:
            errors.append(f"SKILL.md: {count} lines, max {MAX_SKILL_LINES}")

    for name in COMPLIANCE:
        if not (SKILL / "references" / "compliance" / name).exists():
            errors.append(f"compliance/{name}: missing")

    mapping_path = SKILL / "references" / "compliance" / "mapping.md"
    mapping = mapping_path.read_text() if mapping_path.exists() else ""

    seen = set()
    for name, prefix in DOMAINS.items():
        path = SKILL / "references" / "domains" / name
        if not path.exists():
            errors.append(f"domains/{name}: missing")
            continue
        lines = path.read_text().splitlines()
        if len(lines) > MAX_DOMAIN_LINES:
            errors.append(f"{name}: {len(lines)} lines, max {MAX_DOMAIN_LINES}")

        rules = []
        in_fence = False
        for index, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
            if in_fence or not line.startswith("### "):
                continue
            match = HEADING.match(line)
            if not match:
                errors.append(f"{name}:{index + 1}: heading must be '### XXX-NN — Title'")
                continue
            rules.append((match.group(1), index))

        if not MIN_RULES <= len(rules) <= MAX_RULES:
            errors.append(f"{name}: {len(rules)} rules, expected {MIN_RULES}-{MAX_RULES}")

        for position, (rule_id, start) in enumerate(rules):
            end = rules[position + 1][1] if position + 1 < len(rules) else len(lines)
            body = lines[start + 1:end]
            if not rule_id.startswith(prefix + "-"):
                errors.append(f"{name}: {rule_id} must start with {prefix}-")
            if rule_id in seen:
                errors.append(f"{name}: duplicate rule id {rule_id}")
            seen.add(rule_id)
            tags = next((l.strip() for l in body if l.strip()), "")
            if not (tags.startswith("[") and tags.endswith("]")):
                errors.append(f"{name}: {rule_id} has no [reference tags] line under its heading")
            text = "\n".join(body)
            for field in FIELDS:
                if field not in text:
                    errors.append(f"{name}: {rule_id} is missing {field}")
            if rule_id not in mapping:
                errors.append(f"mapping.md: {rule_id} is not listed")

    return errors


if __name__ == "__main__":
    problems = lint()
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s)")
    sys.exit(1 if problems else 0)
