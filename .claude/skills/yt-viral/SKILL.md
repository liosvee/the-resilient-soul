---
name: yt-viral
description: >-
  Find what is actually working in the channel's niche and rank it by how far each video beat
  its OWN channel's median (not raw views), then name the title formula each outlier used. Use
  for "what's working right now", "find viral videos in my niche", "why did this blow up",
  "which competitor videos over-performed", competitor research, a swipe file, and as the
  ranking step inside viral-blueprint before a pick is made. Also checks which title formats
  still work in the niche and which are saturated (formats.py). Reads public listings only;
  writes, never publishes.
---

# yt-viral — rank by multiple over each channel's own median

Raw view counts rank channel size, not ideas. A 400k video on a channel whose median is 2M is a
normal Tuesday; 400k on a channel whose median is 30k is the thing worth studying. This skill
scores every video as a **multiple of its own channel's median** and matches its title against
the 21 hook formulas (`viral-blueprint/scripts/vendor/hooks.json`).

```bash
python3 .claude/skills/yt-viral/scripts/collect.py viral/channels/*.json --format long -o viral/collected.json
python3 .claude/skills/yt-viral/scripts/swipe.py viral/collected.json --min 2.0
python3 .claude/skills/yt-viral/scripts/swipe.py viral/collected.json --min 2.0 --json > viral/swipe.json
```

`scripts/swipe.py` is vendored from
[Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
(MIT, `LICENSE-youtube-agent-skill`) with one change: it reads `hooks.json` from
viral-blueprint's vendor folder. `scripts/collect.py` is this repo's adapter: it turns saved
vidIQ responses or yt-dlp dumps into swipe's input, reusing viral-blueprint's `blueprint.py`
parser. Plain Python 3, no dependencies, no network.

## 1 · Pick the channels

Start from candidates you already have — `viral/outliers.json` / `viral/selection.json` from
viral-blueprint, `vidiq_list_competitors`, `vidiq_similar_channels`, or channels the user names.
5–8 channels in the niche, excluding the user's own, and **at least three of them about the
user's size** (median views within roughly 0.3×–3× of the user's): their outliers show what a
channel like the user's can actually reach. A 500× outlier on a peer channel is a better model
than a 2× video on a channel 100 times bigger. Model the outlier's **topic**; adapt its title
structure and thumbnail to the niche rather than copying them.

## 2 · Collect at least 15 recent uploads per channel

A median needs **at least four videos per channel** (swipe.py skips thinner channels and says
so); 15–30 is a fair median. Use the channel's **recent** uploads, not its most popular — a
"popular" list inflates the median and hides every outlier. Save **one file per channel** as
`<project>/viral/channels/<handle>.json`. Two ways:

- **vidIQ** (5 credits per channel — state the estimate first, check `vidiq_balance`, never
  auto-retry):
  `vidiq_channel_videos channelId=<@handle|UC…> videoFormat=long|short popular=false`
- **yt-dlp** (free, run on the user's machine, public listing only):
  `yt-dlp --flat-playlist -J --playlist-end 30 "https://www.youtube.com/@handle/videos" > viral/channels/handle.json`
  (`/shorts` for Shorts). Flat listings sometimes lack view counts; collect.py drops and counts
  those — fall back to vidIQ for that channel if too many drop.

**Read, do not scrape.** Public listings only; never a logged-in session or the user's account.
Resuming a project: reuse the saved files, do not collect again.

## 3 · Rank

Run `collect.py` (choose `--format long` or `short` to match the video being made), then
`swipe.py --min 2.0`. Lower `--min` to 1.5 for a quiet niche; raise it to 3 when many clear it.
Save the `--json` output as `viral/swipe.json`.

## 3b · Check whether the title format is still working

A title format stops working once many channels copy it. With the same `collected.json`:

```bash
python3 .claude/skills/yt-viral/scripts/formats.py viral/collected.json --my-median <your median>
python3 .claude/skills/yt-viral/scripts/formats.py viral/collected.json --pattern "<format regex>" --json > viral/formats.json
```

It gives every title formula — and any format you are considering, as `--pattern` — a **lift**:
its outlier rate divided by everyone's. `working` (lift ≥ 1.5 on 5+ videos) still beats a random
title here; `saturated` (used by 5+ channels, lift ≤ 1.1) is widely copied and no better than
random; `thin` means too few videos to judge. Prefer a working format that few channels use yet;
avoid a saturated one even if a famous video used it. `--peers-only` limits the read to channels
your size. One vendor's data showed a format at ~4× the typical outlier rate on 6 channels and a
widely copied one at 0.96× on 156 — indicative, not established; your sample is what counts.

## 4 · Read the output

The **multiple is the signal**. The formula line is a judgement about the TITLE's words — not a
claim about why the video worked; say so when you present it.

Hand back:
- the top five with multiple, views vs median, channel, title and formula — peers (channels the
  user's size) first;
- from `formats.py`: which formats are working vs saturated in this sample;
- the formula count among outliers, and the ONE structural thing the top outliers share;
- the harder line: which of these the user could actually make this week, in the channel's
  voice, with what they have.

## 5 · Inside viral-blueprint

viral-blueprint step 2 runs this skill on the channels behind its candidates. A video with a
high multiple **and** high raw views is the strongest pick; a high multiple on a small channel
is the best evidence for an idea; high views at ~1× is channel size, not a formula. Pass the
chosen pick to `blueprint.py dissect` as usual, and the outliers' shared formula to the hook
(step 4) and title (step 6) work.

## Fresh breakouts come first

The same collection also feeds **yt-followup**: if a channel in the niche broke out in its last
3 uploads, a follow-up on that topic and angle is usually the strongest next video — run it
before ranking the wider niche.

## Where results go

Everything this skill writes goes into the **channel's** project folder (`<project>/viral/`,
under the projects directory named in that channel repo's MASTER_CONTEXT.md) — the channel the
keyword is for. Never write it into the shared-skills repo, which holds the skillset only.

## Limits

- The ranking is only as good as the sample: a channel's last 30 uploads, at today's views.
  Very new uploads have not settled — prefer videos at least 3 days old.
- Formulas are English-title patterns; for Japanese or Korean titles use the multiple and
  ignore the formula line.

## The gate

Nothing here publishes. Every run ends with the copy-ready shortlist, and the question:
**make one of these, or look again?**
