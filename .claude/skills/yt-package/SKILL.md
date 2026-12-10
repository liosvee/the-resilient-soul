---
name: yt-package
description: >-
  Write and lint a YouTube video's title and thumbnail text as ONE pairing — checks desktop
  (60) and mobile (40) truncation, thumbnail words that repeat the title, vague words, shouting
  and a missing number — then write the thumbnail brief. Use for "title ideas", "what should I
  call this", "thumbnail text", "my CTR is bad", "package this", "repackage / rename an
  existing video", and as the packaging gate inside viral-blueprint and the channel's title /
  upload steps. Writes only; never publishes. English titles only.
---

# yt-package — the title and the thumbnail are one unit

Writing them separately is why most packaging fails: the thumbnail repeats the title, and half
the click surface says the same thing twice.

```bash
python3 .claude/skills/yt-package/scripts/title.py --title "..." --thumb "THREE WORDS"
python3 .claude/skills/yt-package/scripts/title.py titles.txt --thumb "..."   # one per line, ranked
python3 .claude/skills/yt-package/scripts/title.py --title "..." --thumb "..." --json
```

`scripts/title.py` is vendored unchanged from
[Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
(MIT, `LICENSE-youtube-agent-skill`). Plain Python 3, no dependencies, no network.

## Before you write

1. **Voice.** Use the channel voice this repo already defines — the file CLAUDE.md names for
   brand voice and hard rules (`MASTER_CONTEXT.md`, `channel/CHANNEL_PROFILE.md`,
   `channel/channel.json` or `SERIES_CONTEXT.md`). Do not create a separate voice file.
2. **Evidence.** When `<project>/viral/blueprint.md` exists, keep its winning title *pattern*
   with new words; when `research/keywords.json` exists, the primary keyword goes in the first
   half of the title.
3. **Never invent** a number, result, quote or source. If a figure would help and you do not
   have one, ask for it or write the title without it.

## Rules the tool enforces, and why

- **60 characters** is where desktop search truncates; **40** is a mobile home feed. Both are
  reported because they fail differently: a desktop cut loses the tail, a mobile cut can lose
  the subject. Keep the subject (and keyword) inside the first 40.
- **The thumbnail must not repeat the title.** Different words, same promise — the thumbnail
  carries the emotion, the title carries the payoff/keyword.
- **Three words maximum on the thumbnail** (four is flagged). At feed size a fourth word is a
  grey smear. A channel rule that allows more is a ceiling, not a target.
- **A number, a name or a date** beats every adjective. A named authority (Seneca, Sun Tzu)
  counts as the name.
- **Two all-caps words is the ceiling** before a title reads as spam.

## Write ten, keep three

1. Draft ten titles on different angles (number + outcome, pain → relief, question, named
   authority, identity), each with its thumbnail text.
2. Lint every pairing with `title.py --json`; fix each `duplicate`, `length`, `mobile`,
   `vague` and `front-load` issue and re-run. `no-number` is advice, not a block, when a named
   authority carries the specificity.
3. Score the survivors with `vidiq_score_title` when the channel's step asks for it (credits —
   state the estimate first). vidIQ judges search appeal; the lint judges the click surface.
   A finalist should pass both.
4. Show the user the top three: title · thumbnail text · chars · lint score + remaining issue ·
   vidIQ score. The user picks.
5. For the winner, write the **thumbnail brief**: the subject/expression, framing, the ≤ 3
   words, where the text sits, and what the background must do to hold contrast at feed size.

Save the pairings and scores to `<project>/packaging/pairings.json`:

```json
{"pairings": [{"title": "…", "thumb": "…", "lint_score": 92, "issues": [], "vidiq_score": null}],
 "chosen": 0, "thumbnail_brief": "…"}
```

## Where it plugs in

- **viral-blueprint** step 6 lints every finalist title with its thumbnail text here.
- The channel's own title / packaging step (title-ideation, youtube-packaging, the publish step
  of the pipeline) runs this lint before the user chooses and again on the final upload title.
- Repackaging a live video: lint the current pairing first so the fix targets the actual issue.

## Where results go

Everything this skill writes goes into the **channel's** project folder (`<project>/viral/`,
under the projects directory named in that channel repo's MASTER_CONTEXT.md) — the channel the
keyword is for. Never write it into the shared-skills repo, which holds the skillset only.

## Limits

- English only: word lists and character limits assume Latin script. Do not gate Japanese or
  Korean titles on it.
- The score is a lint, not a CTR prediction. A clean pairing can still miss; a test with
  YouTube's thumbnail A/B (vidiq_youtube_ab_test_*) is the real evidence.

## The gate

Nothing here publishes. Every run ends with the copy-ready title + thumbnail text, and the
question: **ship it, or change it?**
