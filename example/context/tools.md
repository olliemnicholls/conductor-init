# Tools

## Tests

```bash
# (the test command, e.g. pytest, cargo test, npm test)
```

## Commits

(Any sign-off or message conventions. Commits are made on track branches and are never pushed by an agent.)

## Context upkeep

```bash
python tools/check_context.py                                   # lint context/
python tools/archive_track.py context/tracks/NN_slug.md --summary "One line"
```

## Reviews

`tools/review_prompt.py` writes a reviewer prompt from `context/commands/` and numbers
the round from the track's Review log:

```bash
python tools/review_prompt.py plan  context/tracks/NN_slug.md --out /tmp/plan_review.md
python tools/review_prompt.py build context/tracks/NN_slug.md --out /tmp/build_review.md
```

Give the prompt to a Claude subagent, or run it headless with Gemini:

```bash
agy_headless --mode=readonly --model <id> --prompt-file=/tmp/plan_review.md  --output=review.md  # plan
agy_headless --mode=review   --model <id> --prompt-file=/tmp/build_review.md --output=review.md  # build: runs tests in a disposable copy
```
