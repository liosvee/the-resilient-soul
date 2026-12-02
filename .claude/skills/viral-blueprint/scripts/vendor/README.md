# Vendored checkers

`hookscore.py` and `hooks.json` are copied unchanged from
[Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
(MIT, see `LICENSE-youtube-agent-skill`). Plain Python 3, no dependencies, no network calls.

- `hookscore.py`: scores a spoken hook on specificity, address, stakes, curiosity and brevity
  (verdict = 60 % mean + 40 % weakest) and names the hook formula it matches.
- Title + thumbnail linting lives in the `yt-package` skill (`.claude/skills/yt-package/`).

To update, re-copy from upstream and re-run `python3 scripts/test.py`.
