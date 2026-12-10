# SESSION LOG — The Resilient Soul

Inherited lessons from the footage-editing pack are in the git history of the source
toolchain; this log starts with the channel layer.

## 2026-11-16 — Repo created from the relationship-blueprint video toolchain

**What shipped:** the channel layer — `channel/channel.json`, `tools/soul/soul.py` (keyword
ranking, title checks, script lint/scenes, ElevenLabs narration with timestamps, ffmpeg render
with captions and ducked music, chapters, thumbnails, status) and five skills
(`resilient-soul-pipeline`, `niche-keyword-research`, `title-ideation`, `narration-script`,
`faceless-video-build`). Learning config scoped to this repo (`en`, `long`).

**Verified:** offline suite incl. a synthetic end-to-end render (frames inspected, −13.7 LUFS
integrated); keyword parser tested on a real vidIQ `keyword_research` response (markdown tables).

**Not yet verified live:** ElevenLabs narration call, a full 10-minute render's speed, vidIQ
title scoring inside a real run.

## 2026-12-02 — viral-blueprint: hook scoring + title/thumbnail lint

- Vendored `hookscore.py`, `hooks.json` and `title.py` (MIT, Jakeschincariol/youtube-agent-skill) into
  `viral-blueprint/scripts/vendor/`. Step 4 now ranks five hook options before the script is written
  (WEAK < 55 is rewritten); step 6 lints each finalist title with its thumbnail text next to the vidIQ score.
- Offline tests: scripts/tests/test_viral_vendor.py.

## 2026-12-02 — yt-package skill

- New skill `yt-package` (title + thumbnail text as one pairing; `scripts/title.py` vendored MIT from
  Jakeschincariol/youtube-agent-skill). viral-blueprint step 6 now calls it; the vendored copy under
  viral-blueprint/scripts/vendor/ was removed so there is one title.py. Wired into this repo's title /
  packaging steps (see the diff). English titles only.

## 2026-12-02 — yt-viral skill

- New skill `yt-viral`: ranks a niche's videos by multiple over each channel's own median and names the
  title formula (`scripts/swipe.py`, vendored MIT from Jakeschincariol/youtube-agent-skill; reads
  viral-blueprint's hooks.json). `scripts/collect.py` turns saved vidIQ channel listings or yt-dlp dumps
  into its input, reusing blueprint.py's parser. viral-blueprint step 2 now ranks candidates with it.

## 2026-12-02 — shared skills moved to a private shared-skills repo

- blueprint.py, the hook scorer, yt-package and yt-viral (plus their tests) now come from the owner's private
  shared-skills repo via its sync.py. `.claude/shared-skills.json` records the synced
  files; `scripts/tests/test_shared_skills.py` fails if one is edited here. CLAUDE.md explains the flow.

## 2026-12-02 — learning workflow and editing skills now synced

- `evolution/` (except config.json) and 9 editing skills identical across the editor packs are now listed in
  `.claude/shared-skills.json`; content unchanged. Edit them in the shared-skills repo, then re-sync.

## 2026-12-02 — editing skills and tools reconciled across packs

- hook-splitter, hook-variations, reel-recut, recap-video, edl-tighten, capcut-export, arcads-video-edit,
  ai-audio-sound-design, the video-qa skill, `tools/editor`, `tools/video-qa`, `scrub-check.sh` and
  `serve-review.py` had drifted between packs; one reconciled version now comes from the shared-skills repo.
  It carries lint-only cleanups (f-strings, types, eslint via `npm run lint`) and two off-by-default
  features: CJK caption line-breaking in reel-recut and an optional video-qa **frames** layer.
- Cost: the frames layer calls the paid TypeSafe API only when `TYPESAFE_API_KEY` is set; otherwise skipped.

## 2026-12-09 — follow-ups after an outlier; title-format saturation

- New shared skill `yt-followup`: if one of the channel's last 3 uploads is ≥ 3× its median, the next
  uploads follow it up (same topic and angle; keep two of topic / title format / thumbnail, change one).
  viral-blueprint now runs it as step 0, before any niche search.
- yt-viral `formats.py`: lift and working / saturated verdict per title format; at least three peer
  channels (0.3×–3× the channel's median) among those collected. Source figures are one vendor's
  cross-channel data, treated as indicative.

## 2026-12-09 — yt-followup checks niche channels, not this channel

- Step 0 of viral-blueprint now looks for FRESH breakouts on other channels in the niche (a video among a
  channel's last 3 uploads at ≥ 3× that channel's median) using the same `viral/channels/` collection as
  yt-viral; the channel's own uploads are no longer checked.
