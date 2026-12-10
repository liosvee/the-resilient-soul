#!/usr/bin/env python3
"""followup.py - which channels in the niche just had a breakout, and what should a follow-up keep?

    python3 followup.py viral/collected.json
    python3 followup.py viral/collected.json --json > viral/followup.json

Input is collect.py's output for the niche's channels (the same viral/channels/*.json files that
yt-viral ranks): each channel's recent uploads, newest first - `vidiq_channel_videos
popular=false` or `yt-dlp --flat-playlist -J`. Use other channels in the niche, not your own.

For every channel with 8+ uploads it takes the last --window uploads (default 30) for the median
and looks for an outlier (>= --min, default 3x that median) among its --recent latest uploads
(default 10). For the biggest one per channel it:

- compares it with the 8 uploads before it on that channel (title formula, title length, a number
  in the title, duration, shared topic words) - what that channel did differently;
- reports how that channel's uploads since it did - did the topic keep working for them?
- marks it FRESH when it is among the channel's last --follow uploads (default 3): the topic has
  just been proven with this audience and nobody has saturated it yet.

Fresh breakouts are ranked first (then by multiple). The plan for your next upload: make a
follow-up on the breakout's topic and angle - keep two of (topic, title format, thumbnail style),
change the third, never flip the angle, and say something the breakout did not.

One tool vendor reported uploads right after an outlier became outliers about 20% of the time
versus about 1% with no outlier nearby (measured on the channel that had the outlier); treat it
as indicative, not established.
"""
import argparse, importlib.util, json, re, statistics, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "swipe", HERE.parent.parent / "yt-viral" / "scripts" / "swipe.py")
swipe = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(swipe)

STOP = set("""a an and are as at be but by can do does for from get got has have how i if in into is it
its just make more most my no not of on or our out over so than that the their them then there these
they this to too up us very was we what when where which who why will with without you your
video videos vs""".split())
MIN_UPLOADS = 8
RULE = ("Make a follow-up on the breakout's topic and angle: keep two of (topic, title format, "
        "thumbnail style), change the third, never flip the angle, and add something it did not say.")


def words(title):
    return {w for w in re.findall(r"[a-z0-9']+", (title or "").lower()) if len(w) > 2 and w not in STOP}


def describe(v, median):
    t = v.get("title") or ""
    return {"title": t, "views": v["views"], "multiple": round(v["views"] / median, 2) if median else 0,
            "formula": swipe.classify(t), "title_chars": len(t), "has_number": bool(re.search(r"\d", t)),
            "duration": int(v["duration"]) if v.get("duration") else None,
            "published": v.get("published"), "url": v.get("url")}


def newest_first(rows):
    if rows and all(r.get("published") for r in rows):
        return sorted(rows, key=lambda r: r["published"], reverse=True)
    return sorted(rows, key=lambda r: r.get("order", 0))


def analyse_channel(rows, window=30, recent=10, follow=3, lo=3.0):
    """Biggest recent outlier on one channel, or None when the channel has too few uploads."""
    vids = newest_first(rows)[:window]
    if len(vids) < MIN_UPLOADS:
        return None
    median = statistics.median(v["views"] for v in vids)
    cands = [(i, v) for i, v in enumerate(vids[:recent]) if median and v["views"] / median >= lo]
    if not cands:
        return {"channel": vids[0]["channel"], "median": int(median), "uploads": len(vids), "outlier": None}
    idx, hit = max(cands, key=lambda c: c[1]["views"])
    o = describe(hit, median)
    hit_words = words(o["title"])
    comp = []
    for v in vids[idx + 1: idx + 1 + MIN_UPLOADS]:
        d = describe(v, median)
        d["shared_topic_words"] = sorted(hit_words & words(d["title"]))
        comp.append(d)
    since = [describe(v, median) for v in vids[:idx][::-1]]
    def same(key):
        return sum(1 for c in comp if c[key] == o[key])
    durs = [c["duration"] for c in comp if c["duration"]]
    return {
        "channel": vids[0]["channel"], "median": int(median), "uploads": len(vids),
        "outlier": o, "position": idx, "fresh": idx < follow,
        "uploads_since": since,
        "since_also_outliers": sum(1 for s in since if s["multiple"] >= lo),
        "last_8_before": comp,
        "difference": {
            "formula": {"outlier": o["formula"], "same_in_last_8": same("formula")},
            "number_in_title": {"outlier": o["has_number"], "same_in_last_8": same("has_number")},
            "title_chars": {"outlier": o["title_chars"],
                            "last_8_median": int(statistics.median(c["title_chars"] for c in comp)) if comp else None},
            "duration": {"outlier": o["duration"], "last_8_median": int(statistics.median(durs)) if durs else None},
            "topic_words": {"outlier": sorted(hit_words),
                            "uploads_sharing_any": sum(1 for c in comp if c["shared_topic_words"])},
        },
    }


def analyse(rows, window=30, recent=10, follow=3, lo=3.0):
    by = defaultdict(list)
    for r in rows:
        by[r["channel"]].append(r)
    results = [analyse_channel(v, window, recent, follow, lo) for v in by.values()]
    skipped = sorted(c for c, v in by.items() if len(v) < MIN_UPLOADS)
    checked = [r for r in results if r]
    hits = [r for r in checked if r["outlier"]]
    hits.sort(key=lambda r: (not r["fresh"], -r["outlier"]["multiple"]))
    fresh = [r for r in hits if r["fresh"]]
    if fresh:
        top = fresh[0]
        advice = (f"FRESH BREAKOUT: '{top['outlier']['title'][:60]}' on {top['channel']} is "
                  f"{top['outlier']['multiple']}x that channel's median and only {top['position']} upload(s) old"
                  + (f" ({len(fresh)} fresh breakouts in total)." if len(fresh) > 1 else ".")
                  + " Model the next upload as a follow-up on its topic and angle.")
    elif hits:
        advice = (f"No fresh breakout; {len(hits)} older recent outlier(s) - '{hits[0]['outlier']['title'][:60]}' "
                  f"on {hits[0]['channel']} is the strongest. Continue with niche research; weigh these there.")
    else:
        advice = "No recent outlier on any channel checked. Continue with niche research (yt-viral)."
    return {"channels_checked": len(checked), "channels_skipped_under_8_uploads": skipped,
            "outlier_multiple": lo, "fresh_count": len(fresh), "breakouts": hits,
            "rule": RULE, "advice": advice}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("collected")
    ap.add_argument("--window", type=int, default=30, help="recent uploads per channel for its median (default 30)")
    ap.add_argument("--recent", type=int, default=10, help="latest uploads searched for an outlier (default 10)")
    ap.add_argument("--follow", type=int, default=3, help="FRESH if the outlier is this recent (default 3)")
    ap.add_argument("--min", type=float, default=3.0, help="multiple that counts as an outlier (default 3)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rows = json.loads(Path(a.collected).read_text(encoding="utf-8"))
    res = analyse(rows, a.window, a.recent, a.follow, a.min)
    if not res["channels_checked"]:
        sys.exit(f"no channel has the {MIN_UPLOADS}+ recent uploads a median needs")
    if a.json:
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return 0
    print(f"\n  {res['channels_checked']} channels checked"
          + (f"; skipped (under {MIN_UPLOADS} uploads): {', '.join(res['channels_skipped_under_8_uploads'])}"
             if res["channels_skipped_under_8_uploads"] else ""))
    print(f"  {res['advice']}\n")
    for r in res["breakouts"]:
        o, d = r["outlier"], r["difference"]
        print(f"  {'FRESH ' if r['fresh'] else '      '}{o['multiple']:6.1f}x  {r['channel'][:22]:<22} {o['title'][:60]}")
        print(f"          {r['position']} upload(s) ago; {r['since_also_outliers']}/{len(r['uploads_since'])} since also "
              f"broke out | formula {d['formula']['outlier']} (same in {d['formula']['same_in_last_8']}/8) | "
              f"{d['title_chars']['outlier']} vs {d['title_chars']['last_8_median']} chars | "
              f"topic: {', '.join(d['topic_words']['outlier'][:6])}")
    if res["breakouts"]:
        print(f"\n  {res['rule']}")
        print("  Still to compare by eye: the breakout's thumbnail and first 30 seconds against that channel's last 8.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
