#!/usr/bin/env python3
"""followup.py - did one of YOUR recent uploads break out, and what should the next ones keep?

    python3 followup.py viral/own/collected.json
    python3 followup.py viral/own/collected.json --json > viral/followup.json

Input is collect.py's output for your OWN channel (one channel; its recent uploads, newest first -
`vidiq_user_videos`, `vidiq_channel_videos popular=false` or `yt-dlp --flat-playlist -J`).

It takes the last --window uploads (default 30) for the median, looks for an outlier (>= --min,
default 3x the median) among the --recent latest uploads (default 10), and for the biggest one:

- compares it with the 8 uploads before it on title formula, title length, a number in the title,
  duration and shared topic words - the difference is the map for what to repeat;
- reports how the uploads since it did;
- says whether the channel is in FOLLOW-UP MODE: the outlier is among the last --follow uploads
  (default 3), so the next uploads should stay on its topic and angle.

The rule it hands back: keep two of (topic, title format, thumbnail style), change the third -
and never change the angle that drew the audience (a breakout "why you shouldn't X" followed by
"why you should X" lost its audience in one published case).

One tool vendor reported uploads right after an outlier became outliers about 20% of the time
versus about 1% with no outlier nearby; treat that as indicative, not established.
"""
import argparse, importlib.util, json, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "swipe", HERE.parent.parent / "yt-viral" / "scripts" / "swipe.py")
swipe = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(swipe)

STOP = set("""a an and are as at be but by can do does for from get got has have how i if in into is it
its just make more most my no not of on or our out over so than that the their them then there these
they this to too up us very was we what when where which who why will with without you your
video videos vs""".split())


def words(title):
    return {w for w in re.findall(r"[a-z0-9']+", (title or "").lower()) if len(w) > 2 and w not in STOP}


def describe(v, median):
    t = v.get("title") or ""
    return {"title": t, "views": v["views"], "multiple": round(v["views"] / median, 2) if median else 0,
            "formula": swipe.classify(t), "title_chars": len(t), "has_number": bool(re.search(r"\d", t)),
            "duration": int(v["duration"]) if v.get("duration") else None, "published": v.get("published"), "url": v.get("url")}


def newest_first(rows):
    if rows and all(r.get("published") for r in rows):
        return sorted(rows, key=lambda r: r["published"], reverse=True)
    return sorted(rows, key=lambda r: r.get("order", 0))


def analyse(rows, window=30, recent=10, follow=3, lo=3.0):
    chans = {r["channel"] for r in rows}
    if len(chans) > 1:
        raise SystemExit(f"followup.py reads ONE channel (yours); got {len(chans)}: {', '.join(sorted(chans))[:120]}")
    vids = newest_first(rows)[:window]
    if len(vids) < 8:
        raise SystemExit(f"need at least 8 recent uploads for a fair median; got {len(vids)}")
    median = statistics.median(v["views"] for v in vids)
    cands = [(i, v) for i, v in enumerate(vids[:recent]) if median and v["views"] / median >= lo]
    out = {"channel": next(iter(chans)), "uploads_considered": len(vids), "median": int(median),
           "outlier_multiple": lo, "outlier": None, "follow_up_mode": False}
    if not cands:
        out["advice"] = (f"No upload in the last {min(recent, len(vids))} reached {lo:g}x your median "
                         f"({int(median):,}). Model a niche outlier instead (viral-blueprint / yt-viral).")
        return out
    idx, hit = max(cands, key=lambda c: c[1]["views"])
    before = vids[idx + 1: idx + 9]
    since = vids[:idx][::-1]
    o = describe(hit, median)
    hit_words = words(o["title"])
    comp = []
    for v in before:
        d = describe(v, median)
        d["shared_topic_words"] = sorted(hit_words & words(d["title"]))
        comp.append(d)
    def share(key, val):
        return sum(1 for c in comp if c[key] == val)
    diff = {
        "formula": {"outlier": o["formula"], "same_in_last_8": share("formula", o["formula"])},
        "number_in_title": {"outlier": o["has_number"], "same_in_last_8": share("has_number", o["has_number"])},
        "title_chars": {"outlier": o["title_chars"],
                        "last_8_median": int(statistics.median(c["title_chars"] for c in comp)) if comp else None},
        "duration": {"outlier": o["duration"],
                     "last_8_median": int(statistics.median([c["duration"] for c in comp if c["duration"]]))
                     if any(c["duration"] for c in comp) else None},
        "topic_words": {"outlier": sorted(hit_words),
                        "uploads_sharing_any": sum(1 for c in comp if c["shared_topic_words"])},
    }
    out.update({
        "outlier": o, "position": idx, "uploads_since": [describe(v, median) for v in since],
        "last_8_before": comp, "difference": diff,
        "follow_up_mode": idx < follow,
        "rule": "Keep two of (topic, title format, thumbnail style) and change the third. Keep the angle "
                "that drew the audience - same promise, same emotion - never flip it.",
    })
    if out["follow_up_mode"]:
        out["advice"] = (f"FOLLOW-UP MODE: '{o['title'][:60]}' is {o['multiple']}x your median and only "
                         f"{idx} upload(s) old. Make the next 2-3 uploads on its topic and angle before "
                         f"returning to niche research.")
    else:
        out["advice"] = (f"'{o['title'][:60]}' ({o['multiple']}x) broke out {idx} uploads ago; "
                         f"{sum(1 for v in since if v['views'] / median >= lo)} of the {len(since)} uploads "
                         f"since also did. A further follow-up on its topic is still a strong option.")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("collected")
    ap.add_argument("--window", type=int, default=30, help="recent uploads used for the median (default 30)")
    ap.add_argument("--recent", type=int, default=10, help="latest uploads searched for an outlier (default 10)")
    ap.add_argument("--follow", type=int, default=3, help="follow-up mode if the outlier is this recent (default 3)")
    ap.add_argument("--min", type=float, default=3.0, help="multiple that counts as an outlier (default 3)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rows = json.loads(Path(a.collected).read_text(encoding="utf-8"))
    res = analyse(rows, a.window, a.recent, a.follow, a.min)
    if a.json:
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return 0
    print(f"\n  {res['channel']}: median {res['median']:,} over the last {res['uploads_considered']} uploads")
    print(f"  {res['advice']}")
    if res["outlier"]:
        d = res["difference"]
        print(f"\n  outlier vs the 8 uploads before it")
        print(f"    title formula   {d['formula']['outlier']}  (same in {d['formula']['same_in_last_8']}/8)")
        print(f"    number in title {d['number_in_title']['outlier']}  (same in {d['number_in_title']['same_in_last_8']}/8)")
        print(f"    title length    {d['title_chars']['outlier']} chars vs {d['title_chars']['last_8_median']} median")
        print(f"    duration        {d['duration']['outlier']} s vs {d['duration']['last_8_median']} s median")
        print(f"    topic words     {', '.join(d['topic_words']['outlier'][:8])}  "
              f"(shared by {d['topic_words']['uploads_sharing_any']}/8)")
        print(f"\n  {res['rule']}")
        print("  Still to compare by eye: the outlier's thumbnail and first 30 seconds against those 8.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
