#!/usr/bin/env python3
"""Tests for tests/lint_rules.py. Standard library only."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lint_rules  # noqa: E402

F = "`" * 3
PREFIXES = {"api-backend.md": "API", "frontend-web.md": "WEB", "mobile.md": "MOB", "infra-cicd.md": "INF"}


def rule(rid, title="Title"):
    return (
        f"### {rid} — {title}\n"
        "[A01:2025 · CWE-639]\n\n"
        "**Rule:** Do the thing.\n\n"
        f"**Avoid:**\n{F}js\nbad()\n{F}\n\n"
        f"**Do:**\n{F}js\ngood()\n{F}\n\n"
        "**Verify:** A test proves it.\n\n"
    )


def domain_text(prefix, count=10):
    return "Short intro.\n\n" + "".join(rule(f"{prefix}-{n:02d}") for n in range(1, count + 1))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.skill = self.tmp / "skill"
        dom = self.skill / "references" / "domains"
        comp = self.skill / "references" / "compliance"
        dom.mkdir(parents=True)
        comp.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("# Skill\n", encoding="utf-8")
        rows = ["| Rule | Ref |", "|---|---|"]
        for name, prefix in PREFIXES.items():
            (dom / name).write_text(domain_text(prefix), encoding="utf-8")
            rows += [f"| {prefix}-{n:02d} | x |" for n in range(1, 11)]
        (comp / "mapping.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
        for name in ("gdpr.md", "pci-dss.md", "iso27001-soc2.md"):
            (comp / name).write_text("x\n", encoding="utf-8")
        self.dom, self.comp = dom, comp

    def api(self):
        return (self.dom / "api-backend.md").read_text(encoding="utf-8")

    def set_api(self, text):
        (self.dom / "api-backend.md").write_text(text, encoding="utf-8")

    def mapping(self):
        return (self.comp / "mapping.md").read_text(encoding="utf-8")

    def set_mapping(self, text):
        (self.comp / "mapping.md").write_text(text, encoding="utf-8")

    def lint(self):
        return lint_rules.lint(self.skill)

    def assertProblem(self, fragment=None):
        errs = self.lint()
        self.assertTrue(errs, "expected at least one problem")
        if fragment:
            self.assertTrue(any(fragment in e for e in errs), (fragment, errs))
        return errs


class WellFormed(Base):
    def test_clean_tree(self):
        self.assertEqual(self.lint(), [])


class Fences(Base):
    def test_unclosed_fence(self):
        self.set_api(self.api() + f"{F}js\nnever closed\n")
        self.assertProblem("fence")

    def test_unclosed_fence_hides_later_rules(self):
        self.set_api(domain_text("API", 9) + f"{F}js\n" + rule("API-10"))
        self.assertProblem()

    def test_tilde_fence_hides_fake_rule_and_changelog(self):
        extra = "~~~md\n### API-99 — x\n### Changelog\n~~~\n"
        self.set_api(self.api() + extra)
        self.assertEqual(self.lint(), [])

    def test_backtick_fence_not_closed_by_tilde_or_shorter(self):
        self.set_api(self.api() + f"````md\n{F}\n~~~\n")
        self.assertProblem("fence")


class Headings(Base):
    def _bad(self, line):
        self.set_api(self.api() + line + "\n[A01:2025]\n")
        self.assertProblem("heading")

    def test_h4(self):
        self._bad("#### API-10 - x")

    def test_h2(self):
        self._bad("## API-10 — x")

    def test_no_space(self):
        self._bad("###API-10 — x")

    def test_tab(self):
        self._bad("###\tAPI-10 - x")

    def test_indented(self):
        self._bad("   ### API-10 - x")

    def test_hyphen_instead_of_em_dash(self):
        self._bad("### API-10 - x")

    def test_changelog_outside_fence_flagged(self):
        self._bad("### Changelog")


class Fields(Base):
    def test_empty_fields(self):
        text = self.api().replace(
            f"**Avoid:**\n{F}js\nbad()\n{F}\n\n**Do:**\n{F}js\ngood()\n{F}\n\n**Verify:** A test proves it.",
            "**Avoid:**\n\n**Do:**\n\n**Verify:**",
            1,
        )
        self.assertNotEqual(text, self.api())
        self.set_api(text)
        self.assertProblem()

    def test_avoid_without_code_block(self):
        text = self.api().replace(f"**Avoid:**\n{F}js\nbad()\n{F}", "**Avoid:** just prose", 1)
        self.set_api(text)
        self.assertProblem("Avoid")

    def test_markers_only_inside_fence(self):
        body = f"{F}\n**Rule:** a\n**Avoid:**\n**Do:**\n**Verify:** v\n{F}\n"
        self.set_api(
            self.api()
            + "### API-11 — Fenced markers\n[A01:2025]\n\n"
            + body
        )
        self.assertProblem("API-11")

    def test_markers_out_of_order(self):
        text = self.api().replace("**Rule:** Do the thing.\n\n", "", 1).replace(
            "**Verify:** A test proves it.", "**Verify:** A test proves it.\n\n**Rule:** late", 1
        )
        self.set_api(text)
        self.assertProblem("order")

    def test_duplicate_marker(self):
        self.set_api(self.api().replace("**Rule:** Do the thing.", "**Rule:** Do the thing.\n\n**Rule:** again", 1))
        self.assertProblem("Rule")

    def test_substring_marker_not_enough(self):
        self.set_api(self.api().replace("**Verify:** A test", "see **Verify:** A test", 1))
        self.assertProblem("Verify")

    def test_tags_empty(self):
        self.set_api(self.api().replace("[A01:2025 · CWE-639]", "[]", 1))
        self.assertProblem("tags")

    def test_tags_prose(self):
        self.set_api(self.api().replace("[A01:2025 · CWE-639]", "These are prose [A01]", 1))
        self.assertProblem("tags")

    def test_tags_not_directly_under_heading(self):
        self.set_api(self.api().replace("Title\n[A01:2025 · CWE-639]", "Title\n\n[A01:2025 · CWE-639]", 1))
        self.assertProblem("tags")


class Mapping(Base):
    def test_missing_row(self):
        self.set_mapping(self.mapping().replace("| API-01 | x |\n", "", 1))
        self.assertProblem("API-01")

    def test_longer_id_does_not_satisfy_shorter(self):
        self.set_mapping(self.mapping().replace("| API-01 |", "| API-010 |", 1))
        self.assertProblem("API-01")

    def test_substring_elsewhere_does_not_satisfy(self):
        self.set_mapping(self.mapping().replace("| API-01 | x |", "| other | API-01 |", 1))
        self.assertProblem("API-01")

    def test_stale_row(self):
        self.set_mapping(self.mapping() + "| API-50 | x |\n")
        self.assertProblem("API-50")


class References(Base):
    def test_compliance_file_refers_to_missing_rule(self):
        (self.comp / "gdpr.md").write_text("See API-99 for logs.\n", encoding="utf-8")
        self.assertProblem("gdpr.md: refers to API-99")

    def test_skill_refers_to_missing_rule(self):
        (self.skill / "SKILL.md").write_text("# Skill\nSee WEB-42.\n", encoding="utf-8")
        self.assertProblem("SKILL.md: refers to WEB-42")

    def test_domain_file_refers_to_missing_rule(self):
        self.set_api(self.api().replace("Do the thing.", "Do the thing (see MOB-77).", 1))
        self.assertProblem("api-backend.md: refers to MOB-77")

    def test_reference_to_existing_rule_is_fine(self):
        (self.comp / "gdpr.md").write_text("See API-01 and MOB-10.\n", encoding="utf-8")
        self.assertEqual(self.lint(), [])

    def test_framework_identifiers_are_not_rule_references(self):
        (self.comp / "gdpr.md").write_text("CWE-79 and API1:2023 are not rule ids.\n", encoding="utf-8")
        self.assertEqual(self.lint(), [])


class Domains(Base):
    def test_extra_file(self):
        (self.dom / "cloud.md").write_text("x\n", encoding="utf-8")
        self.assertProblem("cloud.md")


class Locale(Base):
    def run_cli(self):
        env = dict(os.environ, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        env.pop("LANG", None)
        return subprocess.run(
            [sys.executable, str(HERE / "lint_rules.py"), str(self.skill)],
            env=env, capture_output=True,
        )

    def test_clean_tree_in_c_locale(self):
        r = self.run_cli()
        self.assertNotIn(b"Traceback", r.stderr)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(b"0 problem(s)", r.stdout)

    def test_error_output_with_non_ascii_in_c_locale(self):
        self.set_api(self.api() + "### API-10 - x\n")
        r = self.run_cli()
        self.assertNotIn(b"Traceback", r.stderr)
        self.assertEqual(r.returncode, 1, r.stderr)
        r.stdout.decode("utf-8")
        self.assertIn("—".encode("utf-8"), r.stdout)


if __name__ == "__main__":
    unittest.main()
