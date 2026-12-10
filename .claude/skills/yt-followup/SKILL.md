---
name: yt-followup
description: >-
  Find FRESH breakouts on other channels in the niche - a video among a channel's last 3 uploads
  at 3x+ that channel's median - and plan the next upload as a follow-up on that topic and angle:
  compare the breakout with that channel's 8 uploads before it (title formula, length, number,
  duration, topic words, then thumbnail and first 30 s by eye) and write a keep-two-change-one
  brief. Use for "what just blew up in my niche", "ride a trend", "follow up on a viral video in my
  niche", and as the first check inside viral-blueprint for every new video. Checks other channels,
  not the user's own. Reads public listings; never publishes.
---

# yt-followup — follow up on what just broke out in the niche

A breakout tells you a topic and angle the niche's audience wants **right now**. The channel that
had it usually follows it up, and its next uploads tend to do well too: one tool vendor reported,
across ~900 channels, that uploads right after an outlier became outliers about **20%** of the
time versus about **1%** with no outlier nearby. Those figures come from the vendor's own tool
and describe the channel that had the outlier — treat them as direction, not law. This skill
looks for those fresh breakouts on **other channels in the niche** (never the user's own) and
plans the user's next upload as a follow-up while the topic is hot and not yet copied.

```bash
python3 .claude/skills/yt-viral/scripts/collect.py viral/channels/*.json --format long -o viral/collected.json
python3 .claude/skills/yt-followup/scripts/followup.py viral/collected.json
python3 .claude/skills/yt-followup/scripts/followup.py viral/collected.json --json > viral/followup.json
```

## 1 · Collect the niche channels' recent uploads

The same collection yt-viral ranks — collect once, use for both. 5–8 channels in the niche
(at least three about the user's size), **excluding the user's own channel**; each channel's last
~30 uploads, newest first, one file per channel in `<project>/viral/channels/`:

- `vidiq_channel_videos channelId=<handle> videoFormat=long|short popular=false` — 5 credits per
  channel; state the estimate first, never auto-retry. Recent uploads, not "popular": a popular
  list hides what is new.
- free: `yt-dlp --flat-playlist -J --playlist-end 30 "https://www.youtube.com/@handle/videos"`
  (`/shorts` for Shorts).

Run long-form and Shorts separately (`collect.py --format long|short`). Resuming: reuse the files.

## 2 · Read the result

`followup.py` checks every channel with 8+ uploads and lists its biggest outlier (default ≥ 3×
that channel's median) among its latest 10 uploads, fresh ones first.

- **FRESH BREAKOUT** (among that channel's last 3 uploads): the strongest candidate for the next
  upload. viral-blueprint uses it as the blueprint source and skips the wider niche search.
- **Older outliers**: no longer fresh; weigh them inside niche research (yt-viral) instead.
- **"N since also broke out"**: the channel's own follow-ups worked too — the topic has legs.
- No outlier anywhere: continue with niche research.

## 3 · Finish the comparison by eye

The script compares what a listing shows. Also compare the breakout with that channel's 8 uploads
before it on:

- **the thumbnail** — `vidiq_get_images` with the IDs, or the thumbnail URLs: subject, text,
  colour, expression;
- **the first 30 seconds** — `vidiq_video_transcript` (credits: state them first): how fast the
  promise lands, what is promised.

What changed on that channel to produce the breakout is the map for the follow-up.

## 4 · Write the follow-up brief

For the user's next upload (and up to two after it while the topic stays fresh), one row each:

| | Topic | Title format | Thumbnail style | Angle |
|---|---|---|---|---|
| Rule | keep two of these three, change one | | | **always keep** |

- **Keep the angle.** The audience came for the breakout's promise and emotion. Published case: a
  breakout "6 reasons you SHOULDN'T buy a tiny home" was followed by the "SHOULD" version, which
  got ~1.5% of its views; uploads that kept the warning tone did far better.
- **Add, don't copy.** Answer what the breakout left open — the questions in its comments
  (`vidiq_comment_insights` on the breakout) are the best follow-up angles. Never re-use its
  script, title or thumbnail; viral-blueprint's copy check still applies.
- **Move fast.** A fresh breakout is worth most in the days after it; once many channels copy the
  topic, `formats.py` will show it saturating.
- The title and thumbnail go through **yt-package**; the hook through viral-blueprint's hook scorer.

Save the brief as `<project>/viral/followup-brief.md` next to `viral/followup.json`.

## Where results go

Everything this skill writes goes into the **channel's** project folder (`<project>/viral/`,
under the projects directory named in that channel repo's MASTER_CONTEXT.md) — the channel the
keyword is for. Never write it into the shared-skills repo, which holds the skillset only.

## Limits

- A channel needs 8+ uploads for a median; very new uploads have not settled — prefer breakouts at
  least 3 days old.
- Topic words are English-word overlap; for Japanese or Korean titles judge topic by eye.
- This plans; it does not write the script, make the video or publish anything.

## The gate

Every run ends with the follow-up brief and the question: **make this follow-up, or go on to wider
niche research?**
