# /review_build [track]

Review a finished build against its plan. Default track: the one with
`Status: building`. Tier: see `workflow.md`, by the track's complexity.

## Reviewer

Spawn a fresh reviewer (no build context). Generate its prompt with
`python tools/review_prompt.py build context/tracks/NN_slug.md`. The reviewer must
not change tracked files or git state, but it must be able to run commands: it runs
the full clean-checkout sequence in `tools.md` (install, compile, build, test) and
reports the results. A Claude subagent can do this. For Gemini, use `agy_headless
--mode=review`, which works in a disposable copy. A reviewer that cannot run
commands is not used for build review. It reads the required reading and the track
file in full, then reads `git diff main...HEAD` and checks:

1. **Fidelity.** Does the code do what the plan intends, phase by phase? List every
   departure, and whether the track file's `Deviation:` lines explain it.
2. **Tests.** Does every phase's `Verify:` have a test, and do they pass when the
   reviewer runs them? Are failure paths covered? Are any tests vacuous?
3. **Invariants.** Are `project.md` and `decisions.md` still true of the code?
4. **Scope.** Is there code the plan did not ask for?

Output: **Major** corrections, **Minor** corrections, the test run, and a verdict:
`NO MAJOR` or `MAJOR`.

## Author

Append the review to the track's Review log (format in `workflow.md`), fix every
correction, and re-run the tests. If the verdict was `MAJOR`, review again. If `NO
MAJOR`, stop. After 2 reviews with major corrections, stop and give the user the
three options in `workflow.md` (another round, approve by override, or reopen the
plan).
