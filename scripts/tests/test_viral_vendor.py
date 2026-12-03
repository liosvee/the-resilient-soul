"""Offline tests for viral-blueprint's hook scorer and the yt-package title/thumbnail linter."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
VENDOR = ROOT / ".claude/skills/viral-blueprint/scripts/vendor"
YTPKG = ROOT / ".claude/skills/yt-package/scripts"
YTVIRAL = ROOT / ".claude/skills/yt-viral/scripts"


def run(script, *args):
    base = YTPKG if script == "title.py" else YTVIRAL if script in ("swipe.py", "collect.py") else VENDOR
    res = subprocess.run([sys.executable, str(base / script), *args],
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



class YtPackageSkillTest(unittest.TestCase):
    def test_skill_is_wired(self):
        skill = (ROOT / ".claude/skills/yt-package/SKILL.md").read_text()
        self.assertIn("name: yt-package", skill)
        self.assertTrue((YTPKG / "title.py").exists())
        vb_path = ROOT / ".claude/skills/viral-blueprint/SKILL.md"
        if not vb_path.exists():
            self.skipTest("viral-blueprint/SKILL.md is channel-specific; checked in channel repos")
        vb = vb_path.read_text()
        self.assertIn(".claude/skills/yt-package/scripts/title.py", vb)
        self.assertNotIn("scripts/vendor/title.py", vb)



class YtViralTest(unittest.TestCase):
    def test_ranks_by_multiple_over_own_channel_median(self):
        with tempfile.TemporaryDirectory() as tmp:
            ch = Path(tmp) / "channels"; ch.mkdir()
            big = [{"videoId": f"A{i:010d}", "title": t, "channelTitle": "Big", "viewCount": v, "duration": "PT9M"}
                   for i, (t, v) in enumerate([("a", 2000000), ("b", 1900000), ("c", 2100000), ("d", 2050000)])]
            big.append({"videoId": "A9999999999", "title": "short", "channelTitle": "Big",
                        "viewCount": 9000000, "duration": "PT40S"})
            (ch / "big.json").write_text(json.dumps({"videos": big}))
            small = {"channel": "Small", "entries": [
                {"id": f"B{i:010d}", "title": t, "view_count": v, "duration": 600} for i, (t, v) in
                enumerate([("x", 5000), ("y", 4000), ("z", 6000), ("Why 9 out of 10 people quit", 80000)])]}
            (ch / "small.json").write_text(json.dumps(small))
            out = Path(tmp) / "collected.json"
            code, _ = run("collect.py", str(ch / "big.json"), str(ch / "small.json"), "--format", "long", "-o", str(out))
            self.assertEqual(code, 0)
            rows = json.loads(out.read_text())
            self.assertEqual(len(rows), 8)  # the Short is dropped
            code, text = run("swipe.py", str(out), "--min", "2.0", "--json")
        self.assertEqual(code, 0)
        res = json.loads(text)["outliers"]
        self.assertEqual(len(res), 1)  # 2M views at ~1x is channel size, not an outlier
        self.assertEqual(res[0]["channel"], "Small")
        self.assertGreater(res[0]["multiple"], 10)
        self.assertEqual(res[0]["formula"], "The Statistic")


if __name__ == "__main__":
    unittest.main()
