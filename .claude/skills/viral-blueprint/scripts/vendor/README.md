# Vendored checkers

`hookscore.py`, `hooks.json` and `title.py` are copied unchanged from
[Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
(MIT, see `LICENSE-youtube-agent-skill`). Plain Python 3, no dependencies, no network calls.

- `hookscore.py`: scores a spoken hook on specificity, address, stakes, curiosity and brevity
  (verdict = 60 % mean + 40 % weakest) and names the hook formula it matches.
- `title.py`: lints a title + thumbnail-text pairing for truncation (60 desktop / 40 mobile),
  duplication between the two, vague words, shouting and a missing number.

To update, re-copy from upstream and re-run `python3 scripts/test.py`.
