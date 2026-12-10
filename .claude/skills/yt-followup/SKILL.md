---
name: yt-followup
description: >-
  Check whether one of the channel's OWN recent uploads broke out, and if so plan the next 2-3
  uploads as follow-ups on its topic and angle: compare the outlier with the 8 uploads before it
  (title formula, length, number, duration, topic words, then thumbnail and first 30 s by eye) and
  write a keep-two-change-one brief. Use for "my video blew up, what next", "a video is doing
  really well", "what should I post after my viral video", "follow up on my best video", and as
  the first check inside viral-blueprint for every new video. Reads public listings; never publishes.
---

# yt-followup — after a breakout, the next uploads matter most

A single outlier rarely lifts a channel by itself. What tends to move it is the uploads right
after it, on the same topic and angle, while the audience that found the outlier is still
arriving. One tool vendor reported, across ~900 channels, that uploads right after an outlier
became outliers about **20%** of the time versus about **1%** with no outlier nearby, and that the
two uploads after a channel's biggest video averaged ~3.7× and ~3.2× usual views versus ~2× for
the three before it. Those numbers come from the vendor's own tool and are not independently
verified — treat them as direction, not law.

```bash
python3 .claude/skills/yt-viral/scripts/collect.py viral/own/*.json -o viral/own/collected.json
python3 .claude/skills/yt-followup/scripts/followup.py viral/own/collected.json
python3 .claude/skills/yt-followup/scripts/followup.py viral/own/collected.json --json > viral/followup.json
```

## 1 · Collect your own recent uploads

The last ~30 uploads of the channel being produced for, newest first, one file in
`<project>/viral/own/`:

- `vidiq_user_videos` (owned channel) or `vidiq_channel_videos channelId=<handle> videoFormat=long|short
  popular=false` — 5 credits; state the estimate first, never auto-retry.
- free: `yt-dlp --flat-playlist -J --playlist-end 30 "https://www.youtube.com/@handle/videos"`
  (`/shorts` for Shorts).

Long-form and Shorts are separate channels for this purpose — run each format on its own
(`collect.py --format long|short`). Resuming a project: reuse the saved files.

## 2 · Read the result

`followup.py` prints the channel median, the biggest outlier (default ≥ 3× median) among the
latest 10 uploads, how it differs from the 8 uploads before it, and how the uploads since did.

- **FOLLOW-UP MODE** (the outlier is among the last 3 uploads): the next 2–3 uploads stay on its
  topic and angle. This takes priority over niche research; viral-blueprint uses the outlier as
  its blueprint source.
- An older outlier: a follow-up is still a strong option; offer it next to niche research.
- No outlier: say so and go on to niche research (viral-blueprint / yt-viral).

## 3 · Finish the comparison by eye

The script compares what a listing can show. Also compare the outlier with those same 8 uploads on:

- **the thumbnail** — `vidiq_get_images` with the IDs, or open the thumbnail URLs: subject, text,
  colour, expression;
- **the first 30 seconds** — `vidiq_video_transcript` (credits: state them first): how fast the
  promise lands, what is promised.

The difference across title, thumbnail, topic and opening is the map.

## 4 · Write the follow-up brief

For each of the next 2–3 uploads, one row:

| | Topic | Title format | Thumbnail style | Angle |
|---|---|---|---|---|
| Rule | keep two of these three, change one | | | **always keep** |

- **Keep the angle.** The audience came for the outlier's promise and emotion. Published case: a
  breakout "6 reasons you SHOULDN'T buy a tiny home" was followed by the "SHOULD" version, which
  got ~1.5% of its views; the later uploads that kept the warning tone did far better.
- **Stay on the topic, widen gently.** Adjacent questions the outlier's comments ask
  (`vidiq_comment_insights` on the outlier) are the best follow-up topics.
- Title and thumbnail for each follow-up still go through **yt-package**; the hook through
  viral-blueprint's hook scorer.

Save the brief as `<project>/viral/followup-brief.md` next to `viral/followup.json`.

## Limits

- 8+ uploads are needed for a median; very new uploads have not settled — prefer outliers at
  least 3 days old.
- Topic words are English-word overlap; for Japanese or Korean titles judge topic by eye.
- This plans; it does not write the script, make the video or publish anything.

## The gate

Every run ends with the follow-up brief and the question: **make these follow-ups, or go back to
niche research?**
