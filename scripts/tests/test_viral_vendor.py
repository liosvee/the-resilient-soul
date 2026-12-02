"""Offline tests for the vendored hook scorer and title/thumbnail linter used by viral-blueprint."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
VENDOR = ROOT / ".claude/skills/viral-blueprint/scripts/vendor"


def run(script, *args):
    res = subprocess.run([sys.executable, str(VENDOR / script), *args],
                         capture_output=True, text=True, timeout=30)
    return res.returncode, res.stdout


class HookScoreTest(unittest.TestCase):
    def test_ranks_a_real_hook_above_a_filler_intro(self):
        with tempfile.TemporaryDirectory() as tmp:
            hooks = Path(tmp) / "hooks.txt"
            hooks.write_text(
                "Hey guys welcome back to the channel, today we are talking about stoicism\n"
                "Why do 9 out of 10 people who read Marcus Aurelius never change how you react to anger?\n")
            code, out = run("hookscore.py", "--json", str(hooks))
        self.assertEqual(code, 0)
        rows = json.loads(out)
        self.assertEqual(len(rows), 2)
        self.assertIn("Marcus Aurelius", rows[0]["hook"])
        self.assertGreater(rows[0]["verdict"], rows[1]["verdict"])
        for key in ("properties", "verdict", "band", "formula"):
            self.assertIn(key, rows[0])


class TitleLintTest(unittest.TestCase):
    def test_flags_thumbnail_that_repeats_the_title(self):
        code, out = run("title.py", "--json", "--title", "Why Strong Men Stay Silent",
                        "--thumb", "STAY SILENT")
        self.assertEqual(code, 0)
        kinds = [k for k, _ in json.loads(out)[0]["issues"]]
        self.assertIn("duplicate", kinds)

    def test_clean_pairing_scores_higher(self):
        _, bad = run("title.py", "--json", "--title",
                     "The Ultimate Amazing Secret Guide To Becoming Incredibly Calm And Powerful Forever",
                     "--thumb", "ULTIMATE CALM SECRET GUIDE NOW")
        _, good = run("title.py", "--json", "--title", "7 Stoic Rules for When Someone Insults You",
                      "--thumb", "DON'T REACT")
        self.assertGreater(json.loads(good)[0]["score"], json.loads(bad)[0]["score"])


if __name__ == "__main__":
    unittest.main()
