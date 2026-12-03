#!/usr/bin/env python3
"""collect.py - turn saved channel listings into swipe.py's input list.

    python3 collect.py viral/channels/*.json --format long -o viral/collected.json

Reads, per file, either a saved vidIQ response (vidiq_channel_videos / vidiq_outliers /
vidiq_get_videos_by_ids — parsed with viral-blueprint's blueprint.py) or a yt-dlp dump
(`yt-dlp --flat-playlist -J <channel>/videos`). Writes one row per video:

    [{"channel": "...", "title": "...", "views": 412000, "url": "...", "duration": 613}]

The channel comes from the record, else the yt-dlp header, else the file name — so save one
file per channel (viral/channels/<handle>.json). Duplicates across files are merged by video ID.
--format long drops Shorts (<= 180 s), --format short keeps only them; records with no view
count are dropped and counted.
"""
import argparse, importlib.util, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "blueprint", HERE.parent.parent / "viral-blueprint" / "scripts" / "blueprint.py")
bp = importlib.util.module_from_spec(_spec); sys.modules["blueprint"] = bp; _spec.loader.exec_module(bp)

SHORT_MAX = 180


def from_ytdlp(data, fallback):
    ch = data.get("channel") or data.get("uploader") or data.get("title") or fallback
    for e in data.get("entries") or []:
        if not isinstance(e, dict) or not e.get("id"):
            continue
        yield e["id"], {"title": e.get("title"), "channel": e.get("channel") or ch,
                        "views": bp.number(e.get("view_count")), "duration": bp.seconds(e.get("duration"))}


def from_vidiq(data, fallback):
    for vid, raw, src in bp.walk_videos(data, fallback):
        r = bp.normalize(vid, raw, src)
        yield vid, {"title": r["title"], "channel": r["channelTitle"] or r["channelId"] or fallback,
                    "views": r["viewCount"], "duration": r["durationSeconds"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--format", choices=["long", "short", "any"], default="any")
    ap.add_argument("-o", "--out")
    a = ap.parse_args(argv)
    rows, no_views, wrong_format = {}, 0, 0
    for f in a.files:
        data = bp.load_json(f)
        stem = Path(f).stem
        gen = from_ytdlp(data, stem) if isinstance(data, dict) and "entries" in data else from_vidiq(data, stem)
        for vid, r in gen:
            if r["views"] is None:
                no_views += 1
                continue
            d = r["duration"]
            if d is not None and ((a.format == "long" and d <= SHORT_MAX) or (a.format == "short" and d > SHORT_MAX)):
                wrong_format += 1
                continue
            rows[vid] = {"channel": r["channel"], "title": r["title"] or "", "views": int(r["views"]),
                         "url": f"https://www.youtube.com/watch?v={vid}", "duration": d}
    out = list(rows.values())
    per = {}
    for r in out:
        per[r["channel"]] = per.get(r["channel"], 0) + 1
    text = json.dumps(out, indent=1, ensure_ascii=False)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    print(f"collected {len(out)} videos from {len(per)} channel(s); dropped {no_views} without views, "
          f"{wrong_format} of the wrong format", file=sys.stderr)
    thin = [f"{c} ({n})" for c, n in per.items() if n < 4]
    if thin:
        print("under 4 videos (swipe.py will skip): " + ", ".join(thin), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
