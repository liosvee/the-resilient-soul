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
YTFOLLOW = ROOT / ".claude/skills/yt-followup/scripts"


def run(script, *args):
    base = (YTPKG if script == "title.py" else YTVIRAL if script in ("swipe.py", "collect.py", "formats.py")
            else YTFOLLOW if script == "followup.py" else VENDOR)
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



class FormatsTest(unittest.TestCase):
    def test_working_vs_saturated_format(self):
        rows = []
        for c, med in enumerate([2000, 5000, 9000, 3000, 4000, 12000, 6000, 2500]):
            for i in range(12):
                title, views = f"Plain topic {c}-{i}", med + (i % 3 - 1) * med // 10
                if i % 4 == 0:
                    title = f"The Anxiety Problem part {i}"
                if c < 2 and i in (1, 5, 9):
                    title, views = f"Stoicism Explained Like You're {5 + i}", med * 6
                rows.append({"channel": f"ch{c}", "title": title, "views": views, "url": "", "duration": 600})
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "c.json"; f.write_text(json.dumps(rows))
            code, out = run("formats.py", str(f), "--json", "--pattern", r"explained like you'?re \d+",
                            "--pattern", r"^the .+ problem", "--my-median", "4000")
        self.assertEqual(code, 0)
        res = {r["format"]: r for r in json.loads(out)["tested_patterns"]}
        self.assertEqual(res[r"explained like you'?re \d+"]["verdict"], "working")
        self.assertEqual(res[r"^the .+ problem"]["verdict"], "saturated")
        self.assertTrue(all(c["peer"] is not None for c in json.loads(out)["channel_medians"]))


class FollowupTest(unittest.TestCase):
    def niche(self, a_views, b_views):
        vids = []
        for ch, views in (("Peer A", a_views), ("Peer B", b_views)):
            for i, v in enumerate(views):
                vids.append({"videoId": f"{ch[-1]}{i:010d}", "title": f"{ch} stoic topic number {i}",
                             "channelTitle": ch, "viewCount": v, "duration": "PT9M",
                             "publishedAt": f"2026-11-{28 - i * 2:02d}T10:00:00Z"})
        vids[2]["title"] = "Why Marcus Aurelius Never Got Angry"
        tmp = tempfile.mkdtemp()
        (Path(tmp) / "niche.json").write_text(json.dumps({"videos": vids}))
        out = Path(tmp) / "collected.json"
        code, _ = run("collect.py", str(Path(tmp) / "niche.json"), "-o", str(out))
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(out.read_text())[0]["published"])
        return out

    def test_fresh_breakout_on_a_niche_channel_ranks_first(self):
        older = [3000, 3000, 3000, 3000, 3000, 20000, 3000, 3000, 3000, 3000]  # Peer B: 5 uploads ago
        f = self.niche([3100, 2900, 48000, 2500, 2700, 3300, 2600, 2800, 3000, 2400, 2950, 3050], older)
        code, out = run("followup.py", str(f), "--json")
        self.assertEqual(code, 0)
        res = json.loads(out)
        self.assertEqual(res["channels_checked"], 2)
        self.assertEqual(res["fresh_count"], 1)
        top = res["breakouts"][0]
        self.assertEqual((top["channel"], top["fresh"]), ("Peer A", True))
        self.assertEqual(top["outlier"]["title"], "Why Marcus Aurelius Never Got Angry")
        self.assertEqual(len(top["last_8_before"]), 8)
        self.assertEqual(len(top["uploads_since"]), 2)
        self.assertFalse(res["breakouts"][1]["fresh"])
        self.assertIn("FRESH BREAKOUT", res["advice"])

    def test_no_breakout_anywhere_says_so(self):
        f = self.niche([3000] * 12, [5000] * 9)
        code, out = run("followup.py", str(f), "--json")
        self.assertEqual(code, 0)
        res = json.loads(out)
        self.assertEqual(res["breakouts"], [])
        self.assertIn("No recent outlier", res["advice"])

if __name__ == "__main__":
    unittest.main()
