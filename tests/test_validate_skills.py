"""Tests for the SKILL.md validator."""

import tempfile
import unittest
from pathlib import Path

from scripts.validate_skills import parse_frontmatter, skill_dirs, validate

GOOD = (
    "---\nname: demo-skill\ndescription: 'Does a thing. Use when: you need the thing.'\n---\n\n"
    "# Demo\n\n## When to Use\n- You need the thing\n\n## Workflow\n1. Do it\n\n"
    "See [README.md](README.md).\n"
)


def make_skill(root: Path, folder: str, skill_md: str | None) -> None:
    d = root / folder
    d.mkdir()
    (d / "README.md").write_text("# Demo\n")
    if skill_md is not None:
        (d / "SKILL.md").write_text(skill_md)


class ParseFrontmatterTests(unittest.TestCase):
    def test_parses_quoted_values(self):
        fm = parse_frontmatter(GOOD)
        self.assertEqual(fm["name"], "demo-skill")
        self.assertTrue(fm["description"].startswith("Does a thing."))

    def test_rejects_missing_frontmatter(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("# No frontmatter\n")


class ValidateTests(unittest.TestCase):
    def test_repository_skills_are_valid(self):
        self.assertEqual(validate(), [])

    def test_flags_missing_skill_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", None)
            self.assertIn("demo-skill: missing SKILL.md", validate(Path(tmp)))

    def test_flags_name_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "other-skill", GOOD)
            errors = validate(Path(tmp))
            self.assertTrue(any("must match folder name" in e for e in errors))

    def test_flags_description_without_trigger(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", "---\nname: demo-skill\ndescription: Does a thing.\n---\n")
            errors = validate(Path(tmp))
            self.assertTrue(any("Use when" in e for e in errors))

    def test_flags_missing_required_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", GOOD.replace("## Workflow", "## Steps"))
            self.assertIn("demo-skill: SKILL.md is missing a '## Workflow' section", validate(Path(tmp)))

    def test_flags_broken_relative_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", GOOD + "\nSee [guide](GUIDE.md#intro).\n")
            errors = validate(Path(tmp))
            self.assertIn("demo-skill: SKILL.md links to missing file 'GUIDE.md#intro'", errors)

    def test_ignores_links_in_code_fences_and_external_urls(self):
        extra = "\n```\n[x](missing.md)\n```\n[site](https://example.com) [top](#demo)\n"
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", GOOD + extra)
            self.assertEqual(validate(Path(tmp)), [])

    def test_flags_skill_missing_from_root_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", GOOD)
            (Path(tmp) / "README.md").write_text("# Catalog\n")
            self.assertIn("README.md: skill catalog does not link ./demo-skill/", validate(Path(tmp)))

    def test_flags_catalog_link_to_removed_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", GOOD)
            (Path(tmp) / "README.md").write_text("[demo](./demo-skill/) [old](./old-skill/)\n")
            self.assertEqual(validate(Path(tmp)), ["README.md links to missing file './old-skill/'"])

    def test_repository_ships_the_expected_skills(self):
        self.assertEqual(
            [d.name for d in skill_dirs()],
            ["creative-ops", "finance-ops", "growth-engine", "revenue-intelligence",
             "sales-pipeline", "sales-playbook", "seo-ops", "voice-guard"],
        )

    def test_accepts_valid_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(Path(tmp), "demo-skill", GOOD)
            self.assertEqual(validate(Path(tmp)), [])


if __name__ == "__main__":
    unittest.main()
