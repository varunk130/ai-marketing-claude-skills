"""The creative-ops sample-size tables must match what the runtime computes."""

import unittest
from pathlib import Path

from scripts.mde_table import END, START, per_arm, render, smallest_detectable_lift

README = Path(__file__).resolve().parent.parent / "creative-ops" / "README.md"


class MdeTableTests(unittest.TestCase):
    def test_readme_matches_generated_tables(self):
        text = README.read_text(encoding="utf-8")
        section = text[text.index(START) + len(START):text.index(END)].strip()
        self.assertEqual(section, render())

    def test_half_percent_ctr_five_percent_lift(self):
        # The headline number quoted in the README prose.
        self.assertEqual(per_arm(0.005, 0.05), 1_280_998)

    def test_more_impressions_detect_smaller_lifts(self):
        self.assertLess(
            smallest_detectable_lift(0.005, 400_000),
            smallest_detectable_lift(0.005, 40_000),
        )


if __name__ == "__main__":
    unittest.main()
