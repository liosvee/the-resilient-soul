#!/usr/bin/env python3
"""formats.py - is a title format still working in this niche, or already saturated?

    python3 formats.py viral/collected.json
    python3 formats.py viral/collected.json --pattern "explained like you'?re \\d+"   # test a format
    python3 formats.py viral/collected.json --my-median 3000 --peers-only            # channels your size
    python3 formats.py viral/collected.json --json > viral/formats.json

Input is collect.py's output (several channels). Every video gets a multiple of its own channel's
median; an outlier is a multiple >= --min (default 3). For each title format - the 21 hook formulas
in hooks.json, or a --pattern regex you are considering - it reports how many videos and channels
use it, its outlier rate, and its LIFT: that rate divided by the niche's overall outlier rate.

  working    lift >= 1.5 on >= 5 videos              - still beats a random title here
  saturated  used by >= --crowd channels, lift <= 1.1 - widely copied and no better than random
  neutral    anything in between
  thin       fewer than 5 videos - no verdict

A format stops working once many channels copy it (one study of a single tool's data saw one format
at 4x the typical outlier rate on 6 channels and a widely copied one at 0.96x on 156 channels -
indicative, not established). This measures your sample, not YouTube: 5-8 channels give a rough
read; more channels give a better one. Titles only - the thumbnail and the topic matter as much.
"""
import argparse, importlib.util, json, re, statistics, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("swipe", HERE / "swipe.py")
swipe = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(swipe)

MIN_VIDEOS, MIN_CHANNEL_VIDEOS = 5, 4


def score(rows, lo):
    """Attach median/multiple per channel; drop channels with too few videos for a median."""
    by = defaultdict(list)
    for r in rows:
        by[r["channel"]].append(r)
    out, medians = [], {}
    for ch, vids in by.items():
        if len(vids) < MIN_CHANNEL_VIDEOS:
            continue
        med = statistics.median(v["views"] for v in vids)
        medians[ch] = med
        for v in vids:
            m = v["views"] / med if med else 0
            out.append({**v, "median": med, "multiple": round(m, 2), "outlier": m >= lo})
    return out, medians


def verdict(n, lift, chans, crowd):
    if n < MIN_VIDEOS:
        return "thin"
    if chans >= crowd and lift <= 1.1:
        return "saturated"
    if lift >= 1.5:
        return "working"
    return "neutral"


def table(videos, key_of, crowd):
    base = sum(v["outlier"] for v in videos) / len(videos) if videos else 0
    groups = defaultdict(list)
    for v in videos:
        for k in key_of(v):
            groups[k].append(v)
    rows = []
    for k, vs in groups.items():
        outl = sum(v["outlier"] for v in vs)
        rate = outl / len(vs)
        lift = rate / base if base else 0.0
        chans = len({v["channel"] for v in vs})
        rows.append({"format": k, "videos": len(vs), "channels": chans, "outliers": outl,
                     "outlier_rate": round(rate, 3), "lift": round(lift, 2),
                     "verdict": "no format" if k == "Unclassified" else verdict(len(vs), lift, chans, crowd),
                     "best": max(vs, key=lambda v: v["multiple"])["title"]})
    rows.sort(key=lambda r: (r["verdict"] in ("thin", "no format"), -r["lift"], -r["videos"]))
    return base, rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("collected")
    ap.add_argument("--min", type=float, default=3.0, help="multiple that counts as an outlier (default 3)")
    ap.add_argument("--crowd", type=int, default=5, help="channels using a format before it can be 'saturated'")
    ap.add_argument("--pattern", action="append", default=[], metavar="REGEX",
                    help="also test a title format of your own (case-insensitive regex); repeatable")
    ap.add_argument("--my-median", type=float, help="your channel's median views, to mark peer channels")
    ap.add_argument("--peers-only", action="store_true", help="only use channels within 0.3x-3x of --my-median")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    rows = json.loads(Path(a.collected).read_text(encoding="utf-8"))
    videos, medians = score(rows, a.min)
    peers = None
    if a.my_median:
        peers = {c for c, m in medians.items() if 0.3 * a.my_median <= m <= 3 * a.my_median}
        if a.peers_only:
            videos = [v for v in videos if v["channel"] in peers]
    if not videos:
        sys.exit("no channel has the 4+ videos a median needs" + (" among your peers" if a.peers_only else ""))

    base, formulas = table(videos, lambda v: [swipe.classify(v["title"])], a.crowd)
    tested = []
    for pat in a.pattern:
        rx = re.compile(pat, re.I)
        _, t = table(videos, lambda v, rx=rx, pat=pat: [pat] if rx.search(v["title"]) else [], a.crowd)
        tested += t or [{"format": pat, "videos": 0, "channels": 0, "outliers": 0, "outlier_rate": 0.0,
                         "lift": 0.0, "verdict": "thin", "best": ""}]

    chans = [{"channel": c, "median": int(m), "peer": (c in peers) if peers is not None else None}
             for c, m in sorted(medians.items(), key=lambda x: x[1])]
    result = {"videos": len(videos), "channels": len({v["channel"] for v in videos}),
              "outlier_multiple": a.min, "base_outlier_rate": round(base, 3),
              "formulas": formulas, "tested_patterns": tested, "channel_medians": chans}
    if a.json:
        print(json.dumps(result, indent=1, ensure_ascii=False))
        return 0

    print(f"\n  {result['videos']} videos from {result['channels']} channels; an outlier is >= {a.min:g}x its "
          f"channel's median; {base:.1%} of all videos are outliers.\n")
    def show(rs):
        for r in rs:
            print(f"  {r['verdict']:<10} lift {r['lift']:4.2f}x  {r['outliers']:>3}/{r['videos']:<4} on "
                  f"{r['channels']:>2} ch   {r['format'][:40]}")
    print("  title formula (hooks.json)"); show(formulas)
    if tested:
        print("\n  your patterns"); show(tested)
    if peers is not None:
        print(f"\n  peers (median within 0.3x-3x of yours): {', '.join(sorted(peers)) or 'none'}")
    print("\n  lift = the format's outlier rate / everyone's. Sample-based and titles only - read it as a hint.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
