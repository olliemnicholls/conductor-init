# /review_plan [track]

Review a track plan. Default track: the one with `Status: proposed`. Tier: see
`workflow.md`, by the track's complexity.

## Reviewer

Spawn a fresh reviewer (no scoping context, read-only). Generate its prompt with
`python tools/review_prompt.py plan context/tracks/NN_slug.md`, which numbers the
round from the Review log. The reviewer reads the required reading and the track
file in full, then:

1. **Motivation trace.** Re-derive the approach from the Motivation alone. Does every
   phase trace back to it? Is anything missing that the motivation requires?
2. **Adjacency.** Search the code, `decisions.md`, `history.md`, `archived_tracks/`
   and `reference/` independently. Does the plan reuse or build on what already
   exists, and are its claims about existing code true?
3. **Buildability.** Could a mini or standard model follow each phase without
   guessing? Are files, interfaces and tests named?
4. **Complexity.** Is the rating justified, and does the floor rule in `workflow.md` hold?
5. **Verification.** Does every phase end in a concrete `Verify:`?

Output: **Major** corrections (a list, each with why), **Minor** corrections (a
list), and a verdict: `NO MAJOR` or `MAJOR`. Definitions are in `workflow.md`.

## Author

Append the review to the track's Review log (format in `workflow.md`). Apply every
correction. If the verdict was `MAJOR`, run the review again. If it was `NO MAJOR`,
set `Status: approved` and stop. After 2 reviews with major corrections, stop and
give the user the three options in `workflow.md` (another round, approve by
override, or reopen scoping).
