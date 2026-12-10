---
name: viral-blueprint
description: >
  Find the most-viewed videos in the channel's niche with vidIQ, pick the top performers, and
  use their script, title, description, hashtags and tags as a BLUEPRINT for an original,
  improved next video — then hand the blueprint to the production lane. Use for "find viral
  videos in my niche and make a better version", "what's blowing up in my niche — copy the
  formula", "use the top video as a blueprint", "remake the best performer but better",
  "reverse-engineer the viral script/title/tags", or "next video based on what's working".
  Runs FIRST for every new video or episode, before any script is written. Skip only when
  revising or resuming an existing project (reuse its saved research) or when the user opts out.
  Never for re-uploading or closely paraphrasing someone else's video.
---

# viral-blueprint — learn from the niche's winners, ship something better

**This is the first stage of every new production.** Resumes and revisions reuse the project's
saved `viral/` files instead of re-running it; the user can opt out for a single video.

Eight steps: **search → select → check script → script blueprint → check title → title
blueprint → metadata blueprint → improved video**. vidIQ does the research through its MCP
server (`.mcp.json`); `scripts/blueprint.py` ranks, dissects and proves originality offline;
`scripts/vendor/hookscore.py` scores hooks offline; the **`yt-package`** skill lints title +
thumbnail pairings; the **`yt-viral`** skill ranks candidates by multiple over their own
channel's median.
The production itself is the existing lane — this skill never renders on its own.

**Blueprint means structure, not words.** Keep what made the video work — hook shape, pacing,
beat order, devices, title pattern, metadata layout. Never reuse its sentences, title wording,
description text, thumbnail art or footage. `blueprint.py check` enforces this; an ERROR blocks
production. Improved means: a sharper hook, a payoff the original only teased, the channel's own
voice and verified quotes, tighter pacing, better-targeted keywords.

## Before you start

- This runs **inside** the [learning workflow](../../../evolution/WORKFLOW.md), not beside it.
  Run `learn.py begin` for the niche first; save every vidIQ response below into that run's
  evidence directory under the ignored `<project>/.evolution/` (or `<project>/viral/`), feed the
  picked videos into `refresh`, and bind the blueprint-driven script and packaging in `apply`.
  Resuming a project? Reuse its saved responses — do not repeat paid calls.
- Read `MASTER_CONTEXT.md`: niche wording, own channel ID (to exclude), brand voice, format
  and hard rules. Missing fields? Ask once and offer to save them there.
- **Cost.** Every vidIQ call used here costs 5 credits (outliers, search, get_videos_by_ids,
  transcript, score_title); `video_watch` / `watch_shortform_content` cost more — check the tool
  description. A typical run is ~12 calls ≈ 60 credits plus one watch job per pick, plus 5 per channel collected via vidIQ
  for the `yt-viral` ranking (0 with yt-dlp). Tell the user
  the estimate before collecting, and check `vidiq_balance` first. Never auto-retry a charged call.

## 0 · Fresh breakouts in the niche first (yt-followup)

Before the wider search, collect 5–8 niche channels' recent uploads — **other channels, never the
user's own**; at least three about the user's size — one file per channel in `viral/channels/`
(`vidiq_channel_videos popular=false` at 5 credits per channel, or free `yt-dlp --flat-playlist
-J`). The same files feed the yt-viral ranking in step 2, so collect them once. Then:

```bash
python3 .claude/skills/yt-viral/scripts/collect.py viral/channels/*.json --format <long|short> -o viral/collected.json
python3 .claude/skills/yt-followup/scripts/followup.py viral/collected.json --json > viral/followup.json
```

- **FRESH BREAKOUT** (a video among a channel's last 3 uploads at ≥ 3× that channel's median):
  that breakout is the blueprint. Skip the wider niche search (step 1, saving its credits),
  dissect it in step 3, and write the next upload as a follow-up: same topic and **same angle**,
  keeping two of (topic, title format, thumbnail style), changing one, and adding what the
  breakout left out. Tell the user before skipping.
- Older outliers only: continue with step 1 and weigh them in step 2.
- No outlier anywhere: continue with step 1.

Uploads right after an outlier break out far more often than others (one vendor's cross-channel
data: ~20% vs ~1% — indicative, measured on the channel that had the outlier).

## 1 · Search the niche for viral videos

Long-form (any supported language) — outliers find videos beating their own channel's average:

```
vidiq_outliers  keyword="<niche>"  contentType="long"  language="en"  sort="viewCount"  limit=30
                minEngagementRate=0.02     # drops re-upload farms
```

Shorts: `contentType="short"` works for English. Add a raw-popularity pass so "most views" is not
only "most over-performing":

```
vidiq_youtube_search  query="<niche>"  type=["video"]  order="viewCount"  limit=25
                      videoDuration="short"|"medium"  publishedAfter=<window start>
```

Save each raw response as JSON (`viral/outliers.json`, `viral/search.json`). Then refresh stats,
descriptions and tags for every candidate ID in one call (≤ 50 IDs) and save that too:

```
vidiq_get_videos_by_ids  videoIds=[...]   →  viral/refresh.json
```

## 2 · Select the ones with the most views

```bash
python3 <skill>/scripts/blueprint.py select viral/outliers.json viral/search.json viral/refresh.json \
  --format long --niche "<niche>" --exclude-channel <own channel ID or @handle> \
  --max-age-days 365 --top 3 -o viral/selection.json
```

Ranks by view count after dropping the wrong format (Shorts ≤ 180 s), your own channel, uploads
younger than 3 days (views not settled) and records without a view count. One pick per channel by
default (`--per-channel`) so the blueprint is a pattern, not one creator's style. Narrow
`--max-age-days` when comparing raw views — a 3-year-old video wins on age alone. The full cohort
is saved, not just the winners. Show the user the top picks and let them choose (default: #1).

**Then rank by multiple with `yt-viral`.** Raw views rank channel size. For the channels behind
the top 5–8 candidates, collect their recent uploads (one file per channel in
`viral/channels/`; vidIQ `vidiq_channel_videos popular=false` at 5 credits per channel, or free
`yt-dlp --flat-playlist -J`) and run:

```bash
python3 .claude/skills/yt-viral/scripts/collect.py viral/channels/*.json --format <long|short> -o viral/collected.json
python3 .claude/skills/yt-viral/scripts/swipe.py viral/collected.json --min 2.0 --json > viral/swipe.json
```

Show the user both lists. Prefer a pick with a high multiple (≥ 2×) **and** high views; a high
multiple on a small channel is the best evidence for an idea, high views at ~1× is just channel
size. Note the formula the outliers share — it feeds the hook (step 4) and title (step 6).
Then check the title formats with `formats.py` (same `collected.json`, `--my-median <channel
median>`): prefer a format marked **working** that few channels use; avoid one marked
**saturated** (widely copied, no better than random), even if the pick used it. Rank peer
channels (median within 0.3×–3× of the user's) first — at least three of the channels you
collect should be the user's size.
Include the channel-collection credits in the run's estimate; reuse saved files on resume.

## 3 · Check the script

```
vidiq_video_transcript  videoId=<pick>  language="en"   →  viral/<id>.transcript.json
vidiq_video_watch (long) | vidiq_watch_shortform_content (Short)  →  save job ID, poll, save analysisText
```

The transcript is the spoken script, not the creator's written one; no captions → record the gap.
The watch analysis gives pacing, visuals and cuts. Then:

```bash
python3 <skill>/scripts/blueprint.py dissect viral/selection.json --video <pick> \
  --transcript viral/<id>.transcript.json -o viral/blueprint.json
```

`blueprint.md` shows runtime, words per minute, the hook window (first 30 s long / 3 s Short),
a 10-slice beat map with the devices in each slice (questions, open loops, lists, contrast turns,
CTAs), and the title and metadata anatomy.

## 4 · Use it as the blueprint for the next script

Write the **next video's** script as `<project>/script.md` in the brand voice from
MASTER_CONTEXT.md, using the blueprint as a structural brief. Markdown: `## ` headings are
chapters/sections and `[bracketed]` lines are visual or stage notes — the checker ignores both
and compares only spoken text.

- **Score the hook before writing the rest.** Draft FIVE opening lines for the hook window —
  one per formula in `scripts/vendor/hooks.json` that fits the blueprint's hook shape — save
  them one per line as `viral/hooks.txt`, then rank them:

  ```bash
  python3 <skill>/scripts/vendor/hookscore.py viral/hooks.txt
  python3 <skill>/scripts/vendor/hookscore.py --json viral/hooks.txt > viral/hooks.json
  ```

  Open the script with the winner. Below 55 (WEAK) → rewrite using the `weakest` fix it prints
  and re-score; don't proceed on a WEAK hook. Show the user the top two with scores. The scorer
  separates bad hooks from real ones but barely ranks good ones against each other — treat a low
  score as a reason to rewrite, never a high score as a promise.
- Same job per beat (hook → promise → numbered payoffs → turn → close), your own topic angle,
  examples and claims you can stand behind. Beat count and pacing within ±15 % of the source.
- Improve on it: answer the question the hook raises earlier, cut beats the watch analysis flags
  as slow, close the open loop the original left vague, end on the channel's own CTA.
- Then prove originality and channel rules:

```bash
python3 <skill>/scripts/blueprint.py check viral/blueprint.json --script <project>/script.md
```

## 5 · Check the title

`blueprint.md` → title anatomy: length, number, question, brackets, CAPS, "you", power words,
colon/dash split, and a slot pattern (`Why Strong Men {…}`). Pull 3–5 other picks' titles from
`selection.json` to see which patterns repeat across channels — a pattern shared by several
winners is stronger evidence than one title.

## 6 · Use it as the blueprint for the title

Draft 5+ titles that keep the winning **pattern** with new words and the channel's topic. Score
them (`vidiq_score_title type=long|short channelId=<own>`), optionally get more with
`vidiq_generate_titles`, keep the best under 70 chars, then:

```bash
python3 <skill>/scripts/blueprint.py check viral/blueprint.json --title "<chosen title>"
```

ERROR at ≥ 80 % similarity to the source title. The output lists which source patterns you kept.

**Then lint the title and thumbnail as one pairing with `yt-package`.** For each finalist, write the thumbnail
text (≤ 3 words, saying what the title does *not*) and run:

```bash
python3 .claude/skills/yt-package/scripts/title.py --title "<title>" --thumb "<THUMB TEXT>" --json
```

Fix every `duplicate` (thumbnail repeats a title word), `length`/`mobile` (the subject must
survive the ~40-char mobile cut) and `vague` issue before the user picks. Present each finalist
with its vidIQ score *and* its lint score; save both in `viral/titles.json`. vidIQ judges search
appeal, the lint judges the click surface — a title needs to pass both.

## 7 · Description, hashtags and tags → improved versions

From `blueprint.md`: the above-the-fold line, links, timestamps, hashtags and tag set. Improve,
don't copy:

- Description: your own first 150 characters with the main keyword, real chapters from the
  final cut (long-form only), the channel's links. No sentences lifted from the source.
- Tags: keep the source's relevant descriptors, add keywords from `vidiq_keyword_research` for
  the niche and the channel's own terms; ≤ 500 characters.
- Hashtags: 3–5 relevant ones; the first three show above the title.

Write `<project>/upload.json` as `{"title": …, "description": …, "tags": […]}`, then:

```bash
python3 <skill>/scripts/blueprint.py check viral/blueprint.json --script <project>/script.md \
  --upload <project>/upload.json -o viral/check.json
```

## 8 · Make the improved video — hand off to the existing pipeline

**The Resilient Soul (this repo's channel) is faceless and narrated:** inside
`resilient-soul-pipeline` this skill runs after `niche-keyword-research` with the primary
keyword as the niche query; steps 5–6 feed `title-ideation` (≥ 3 titles, user picks), step 4
feeds `narration-script`, and the production lane is `faceless-video-build` — no footage to
capture. The footage hand-off below applies to camera-led videos only.

With `check` at 0 errors, turn the blueprint into a production brief and hand off to
**video-edit-pipeline**. For footage-based videos the brief is what to capture:

- `script.md` → the read-through for recording (talking head or voiceover takes).
- A shot list from the beat map and the watch analysis: what is on screen per beat, where the
  cuts, captions, inserts and payoff land.
- Footage in hand → `video-edit-pipeline` Stage 0 picks the lane from what was handed over
  (reel-recut, talking-head-image-overlays, recap-video, branded-ad-edit …), passing
  `viral/blueprint.md` as the pacing/style reference. All its cost gates, QA and review-canvas
  delivery apply unchanged.

If the user has no footage yet, stop here and deliver the script, shot list and `upload.json`
as the recording kit.

After rendering, compare the actual pacing to the blueprint (beat starts vs the 10-slice map) in
the QA report. Re-run `check` if the script or packaging changed after review notes.

## Hand-off record

Keep in `<project>/viral/`: the saved vidIQ responses, `selection.json`, `blueprint.json/.md`,
`check.json`, `hooks.txt`/`hooks.json` (hook scores), `titles.json` (vidIQ + lint scores and
thumbnail text), and a short `NOTES.md` listing what was kept from
the blueprint and what was deliberately improved. These are media-side project files — never
commit them to this repo. Generic lessons go through the learning workflow's sanitized knowledge.

## Honest limits

- "Most views" is within the sampled cohort, not the whole niche. Views are not CTR, retention
  or proof of *why* a video worked.
- A transcript is not the original script; missing captions stay a recorded gap.
- The originality check is lexical. It catches copied sentences, not a too-close idea — keep the
  angle your own.
