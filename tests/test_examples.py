"""Worked examples must show the output the code actually produces."""

import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class WinLossExampleTests(unittest.TestCase):
    def test_pasted_output_matches_script(self):
        doc = (ROOT / "examples" / "revenue-intelligence-win-loss.md").read_text(encoding="utf-8")
        pasted = re.search(r"## Output\n\n```text\n(.*?)\n```", doc, re.DOTALL).group(1)
        run = subprocess.run(
            [sys.executable, str(ROOT / "examples" / "win_loss_odds.py")],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(pasted, run.stdout.rstrip("\n"))


if __name__ == "__main__":
    unittest.main()
