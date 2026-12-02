# Edit spec fields (`spec.json`)

Paths are relative to the spec file unless absolute. See `../assets/spec.example.json`
for a full working example.

| field | type | notes |
|---|---|---|
| `source` | path | input vertical mp4 (default canvas 1080x1920) |
| `output` | path | rendered mp4 destination |
| `work_dir` | path | scratch dir for the font, overlay.mov, filt.txt (default `_reel_work`) |
| `font` | path | TTF to use; auto-downloaded from `style.font_url` if missing |
| `width` / `height` | number | canvas size (defaults 1080 / 1920) |
| `duration` | number | source seconds; omit to auto-probe with ffprobe |
| `style` | object | brand styling — see the style table below. Omit to accept the example-brand defaults |
| `banner` | [string] | **optional** — omit it (along with `captions`/`callouts`) for a graphics-free raw cut; the overlay pass is skipped entirely |
| `banner` (styling) | [string] | 1-2 pre-broken lines, uppercased automatically; auto-shrinks to fit width |
| `banner_cy` | number | banner box vertical center (default 320, ~13-23% from top) |
| `captions` | [{start,end,text}] | times in ORIGINAL seconds; text is the cleaned phrase. <= ~6 words, <= 2 lines |
| `captions[].lines` | [string] | optional pre-broken lines, drawn as given instead of wrapping `text` at spaces — use it for languages without spaces (Japanese/Chinese: break at phrase boundaries, e.g. BudouX). `text` may then be omitted; it defaults to the lines joined with no separator |
| `captions[].phrases` | [string] | optional karaoke phrases (BudouX 文節 for Japanese), in order, spelling the caption (spaces/punctuation ignored). A phrase may cross a line break; both parts light together. Default: one phrase per line for `lines`, one per word for wrapped `text` |
| `callouts` | [{start,end,text,cy,size,suppress_captions}] | accent box shown over `[start,end]` (original time). `cy` default 620; `suppress_captions` = caption indices to hide while it's up so words aren't doubled |
| `silence_cut` | {enabled,noise_db,min_pause,edge} | remove pauses for the tight feel. defaults noise_db -30, min_pause 0.13, edge 0.035 (speech kept each side of a removed pause) |
| `manual_cuts` | [[start,end]] | explicit removals in ORIGINAL seconds (stumbles, bad takes, VAD-planned cuts); merged with silence cuts |
| `words` | path | optional word-timing JSON of the SOURCE (whisper.cpp `-ojf` output, OpenAI `verbose_json`, or a flat `[{text,start,end}]` array). When set, the QA manifest includes source words remapped onto the output timeline — the input seam checks need |
| `alignment` | path | ElevenLabs character timestamps for the SOURCE audio: the text-to-speech `/with-timestamps` response (its `alignment` is used, else `normalized_alignment`) or a bare `{characters, character_start_times_seconds, character_end_times_seconds}`. Needed by `caption_highlight`. Captions are matched to it in order, ignoring spaces and punctuation, so a caption may drop the script's 。/、 |
| `fps` | number or `"source"` | output frame rate (default 30). `"source"` probes the input — use it when handing a 60fps master to a client's editor |
| `crf` / `preset` | number / string | x264 quality/speed (defaults 18 / veryfast) |
| `qa_intentional` | object | free-form notes passed through to the QA manifest (things a checker should not flag) |

## `style` fields (all optional; defaults are the EXAMPLE brand)

| key | default | notes |
|---|---|---|
| `accent_color` | `#8030F8` | banner + callout box fill (the example brand's purple — use yours) |
| `text_color` | `#FFFFFF` | all text |
| `stroke_color` | `#000000` | caption outline color |
| `font_url` | Montserrat variable TTF (Google OFL) | downloaded to `work_dir` on first run; use a VARIABLE font so named weights work |
| `banner_weight` | `Black` | variable-font named instance for the banner |
| `caption_weight` | `ExtraBold` | for captions and callout text |
| `banner_size` | 76 | base px; auto-shrinks until the pre-broken lines fit |
| `caption_size` | 64 | base px; auto-shrinks/wraps to <= 2 lines |
| `callout_size` | 66 | base px; a callout's own `size` field overrides |
| `caption_stroke` | 11 | caption outline width, px |
| `caption_cy` | 1560 | caption block vertical center (bottom third of 1920) |
| `caption_fixed_size` | `false` | `true` = never shrink below `caption_size`; a line wider than the frame margin is drawn anyway and logged as a `WARN` |
| `caption_max_chars` | `null` | per-line character cap for pre-broken `lines`. A longer line is hard-broken at the cap with kinsoku rules (never start a line with 、。！？ー or small kana, never end on an opening bracket), and a `WARN` naming the line is printed and stored as `warnings` on that caption's QA-manifest event. Fix such lines in the script; the break is a fallback |
| `caption_max_lines` | 2 | lines per caption; more is a `WARN` when lines are pre-broken |
| `caption_highlight` | `false` | karaoke: recolor the phrase being spoken (the outline is kept). Each phrase is lit from its first character's start time to its last character's end time in `alignment`; during a pause between phrases nothing is lit. The caption's font and line breaks never change while it moves. A caption that can't be matched is drawn unlit with a `WARN`; the QA manifest lists each caption's `phrases` with output start times. A character lasting over 4× the alignment's median (a pause the TTS folded into it) has its start clamped to 2 medians before its end, with a `note:` on stderr. |
| `caption_highlight_color` | `null` | highlight color; `null` = `accent_color` |

With none of the caption keys above set and no `lines`, captions behave exactly as before (wrap at
spaces, shrink to fit, <= 2 lines).

Capture these values off a reference reel when matching an existing style: sample the
box color from a frame, identify the font, note the banner/caption positions as a
fraction of frame height.

## How timing works when cutting
All caption/callout/manual times are in the ORIGINAL timeline. The script removes the
cut spans, then maps every caption/callout window through `new_t()` (cumulative kept
duration) onto the shortened timeline — so captions stay in sync with the tightened
audio automatically. You author times against the raw clip; the script handles the rest.

## Tuning the "talking over myself" feel
- Tighter: lower `edge` (e.g. 0.03) and/or `min_pause` (e.g. 0.11).
- Looser: raise `edge`.
- If the join clicks because of a music bed, raise/lower `noise_db` or set `silence_cut.enabled:false`
  and rely on `manual_cuts` only.
- For literal voice OVERLAP (one phrase crashing into the next), that needs an
  acrossfade chain — not built in; tell the user if they ask for more than butt-together.
