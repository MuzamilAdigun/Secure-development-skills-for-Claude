#!/usr/bin/env python3
"""Lint the secure-by-design skill content. Exit 1 on any problem.

Usage: python3 tests/lint_rules.py [SKILL_DIR]
"""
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
COMPLIANCE = ("mapping.md", "gdpr.md", "pci-dss.md", "iso27001-soc2.md")
FIELDS = ("**Rule:**", "**Avoid:**", "**Do:**", "**Verify:**")
CODE_FIELDS = ("**Avoid:**", "**Do:**")
HEADING = re.compile(r"^### ([A-Z]{3}-\d{2}) — \S.*$")
RULE_LIKE = re.compile(r"^\s*#{1,6}\s*[A-Z]{3}-\d")
TAGS = re.compile(r"^\[[^\[\]]+\]$")
FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
MAPPING_ID = re.compile(r"^\|\s*([A-Z]{3}-\d{2})\s*\|")
RULE_REFERENCE = re.compile(r"\b((?:API|WEB|MOB|INF)-\d{2})\b")
MAX_SKILL_LINES = 200
MAX_DOMAIN_LINES = 500
MIN_RULES, MAX_RULES = 10, 20


def read(path, errors, label):
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.append(f"{label}: not valid UTF-8")
        return ""


def scan_fences(lines):
    """Return (kinds, unclosed). kinds[i] is 'open', 'close', 'in' or None (prose)."""
    kinds = []
    fence = None  # (char, length)
    for line in lines:
        if fence is None:
            m = FENCE_OPEN.match(line)
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
                kinds.append("open")
            else:
                kinds.append(None)
            continue
        m = re.match(r"^ {0,3}(`+|~+)\s*$", line)
        if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1]:
            fence = None
            kinds.append("close")
        else:
            kinds.append("in")
    return kinds, fence is not None


def check_rule(name, rule_id, lines, kinds, start, end, errors):
    """Validate one rule; lines[start] is its heading, rule body is start+1..end."""
    tags = lines[start + 1] if start + 1 < end else ""
    if not (TAGS.match(tags.rstrip()) and tags.strip()[1:-1].strip()):
        errors.append(f"{name}:{start + 1}: {rule_id} tags line must directly follow the heading and look like [A01:2025 · CWE-nnn]")

    positions = {}
    for field in FIELDS:
        hits = [i for i in range(start + 1, end) if kinds[i] is None and lines[i].startswith(field)]
        if len(hits) != 1:
            errors.append(f"{name}: {rule_id} must have {field} exactly once at line start outside code fences (found {len(hits)})")
        if hits:
            positions[field] = hits
    if any(len(h) != 1 for h in positions.values()) or len(positions) != len(FIELDS):
        return
    order = [positions[f][0] for f in FIELDS]
    if order != sorted(order):
        errors.append(f"{name}: {rule_id} fields must be in order Rule, Avoid, Do, Verify")
        return
    bounds = order + [end]
    for index, field in enumerate(FIELDS):
        first, last = bounds[index], bounds[index + 1]
        inline = lines[first][len(field):].strip()
        rest = [i for i in range(first + 1, last)]
        if not inline and not any(lines[i].strip() for i in rest):
            errors.append(f"{name}: {rule_id} {field} has no content")
        elif field in CODE_FIELDS and not any(kinds[i] == "open" for i in rest):
            errors.append(f"{name}: {rule_id} {field} needs a fenced code block")


def lint(skill_dir=SKILL):
    skill_dir = Path(skill_dir)
    errors = []

    skill = skill_dir / "SKILL.md"
    if not skill.exists():
        errors.append("SKILL.md: missing")
    else:
        count = len(read(skill, errors, "SKILL.md").splitlines())
        if count > MAX_SKILL_LINES:
            errors.append(f"SKILL.md: {count} lines, max {MAX_SKILL_LINES}")

    for name in COMPLIANCE:
        if not (skill_dir / "references" / "compliance" / name).exists():
            errors.append(f"compliance/{name}: missing")

    mapping_path = skill_dir / "references" / "compliance" / "mapping.md"
    mapping_ids = None
    if mapping_path.exists():
        text = read(mapping_path, errors, "mapping.md")
        mapping_ids = {m.group(1) for m in (MAPPING_ID.match(l) for l in text.splitlines()) if m}

    domains_dir = skill_dir / "references" / "domains"
    if domains_dir.is_dir():
        for extra in sorted(domains_dir.glob("*.md")):
            if extra.name not in DOMAINS:
                errors.append(f"domains/{extra.name}: unexpected file (allowed: {', '.join(DOMAINS)})")

    seen = set()
    for name, prefix in DOMAINS.items():
        path = domains_dir / name
        if not path.exists():
            errors.append(f"domains/{name}: missing")
            continue
        lines = read(path, errors, name).splitlines()
        if len(lines) > MAX_DOMAIN_LINES:
            errors.append(f"{name}: {len(lines)} lines, max {MAX_DOMAIN_LINES}")

        kinds, unclosed = scan_fences(lines)
        if unclosed:
            errors.append(f"{name}: file ends inside an unclosed code fence")

        rules = []
        for index, line in enumerate(lines):
            if kinds[index] is not None:
                continue
            match = HEADING.match(line)
            if match:
                rules.append((match.group(1), index))
            elif line.startswith("### ") or RULE_LIKE.match(line):
                errors.append(f"{name}:{index + 1}: heading must be '### XXX-NN — Title'")

        if not MIN_RULES <= len(rules) <= MAX_RULES:
            errors.append(f"{name}: {len(rules)} rules, expected {MIN_RULES}-{MAX_RULES}")

        for position, (rule_id, start) in enumerate(rules):
            end = rules[position + 1][1] if position + 1 < len(rules) else len(lines)
            if not rule_id.startswith(prefix + "-"):
                errors.append(f"{name}: {rule_id} must start with {prefix}-")
            if rule_id in seen:
                errors.append(f"{name}: duplicate rule id {rule_id}")
            seen.add(rule_id)
            check_rule(name, rule_id, lines, kinds, start, end, errors)

    if mapping_ids is not None:
        for rule_id in sorted(seen - mapping_ids):
            errors.append(f"mapping.md: {rule_id} is not listed")
        for rule_id in sorted(mapping_ids - seen):
            errors.append(f"mapping.md: {rule_id} has a row but no such rule exists")

    # Every rule id mentioned anywhere in the skill must be a rule that exists.
    referencing = [(skill_dir / "SKILL.md", "SKILL.md")]
    referencing += [(domains_dir / name, name) for name in DOMAINS]
    referencing += [
        (skill_dir / "references" / "compliance" / name, name)
        for name in COMPLIANCE
        if name != "mapping.md"
    ]
    for path, label in referencing:
        if not path.exists():
            continue
        lines = read(path, errors, label).splitlines()
        kinds, _ = scan_fences(lines)
        # Code examples may contain look-alike tokens (ticket keys), so only prose counts.
        prose = "\n".join(line for line, kind in zip(lines, kinds) if kind is None)
        mentioned = set(RULE_REFERENCE.findall(prose))
        for rule_id in sorted(mentioned - seen):
            errors.append(f"{label}: refers to {rule_id}, which is not a rule")

    return errors


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    problems = lint(argv[1] if len(argv) > 1 else SKILL)
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
