# Workflow

## Models

All models run at **high effort**. Pick a tier, then a model in it. Claude models
run as subagents (Agent tool, `model`, `effort: high`). Gemini models run through
`agy_headless`: `--mode=readonly` for plan reviews, and `--mode=review` for build
reviews, which runs the agent in a disposable copy of the project so it can run
the tests. Generate reviewer prompts with `tools/review_prompt.py`. Check ids with
`agy models` and edit this list when it goes stale.

- **mini**: Claude Haiku; Gemini Flash-Lite
- **standard**: Claude Sonnet (`claude-sonnet-5-5-high`); Gemini Flash (`gemini-3.8-flash-high`); Gemini Hydrogen (`gemini-4-hydrogen-high`)
- **large**: Claude Opus (`claude-opus-5-5-high`); Gemini Carbon (`gemini-4-carbon-high`)

| Step | Low | Medium | High | xHigh |
| :--- | :--- | :--- | :--- | :--- |
| Scoping (`/scope`) | standard | standard | large | large |
| Plan review | standard | standard | large | large |
| Build (`/build`) | mini | standard | standard | standard |
| Build review | standard | standard | large | large |

A reviewer is a fresh agent with no scoping context, and a different model family
from the author where possible.

## Lifecycle

`scope -> review plan -> build -> review build -> close track`

A track's `Status:` line moves `proposed -> approved -> building -> built -> closed`.
`/scope` creates it as `proposed`; a plan review with no major corrections makes it
`approved`; `/build` sets `building`, then `built` once the build review passes;
`/close_track` sets `closed`.

## Tracks

- One file per track: `tracks/NN_slug.md` (snake_case), from `tracks/_template.md`.
  The plan, review log and completion report all live in it.
- Complexity is `Low | Medium | High | xHigh`. Touching a safety invariant in
  `project.md` is at least High.
- The plan opens with the motivation, so scoping, reviewers and builders all see it.
  Every phase must trace back to it.

## Git

- `/build` needs a clean working tree, so `git diff main` is exactly the track.
  Commit or stash first. The approved plan is committed before building.
- Branch `track_<file stem>` from `main`. If other work is in progress, use a
  worktree (`git worktree add ../<repo>_<stem> -b track_<stem>`) instead. It is
  merged back and removed at `/close_track`.
- Commit at the end of each phase. Merge with `git merge --ff-only` at
  `/close_track`. An agent never pushes.

## Reviews

- **Major** correction: the plan (or build) does not trace back to its Motivation;
  takes the wrong approach; ignores relevant existing code or an adjacency finding;
  or is ambiguous enough that two builders would diverge. For a build, also: code
  that departs from the plan's intent, missing or failing tests, a broken invariant.
  Everything else is **minor**.
- Review, fix, and review again until a review has **no major corrections**. Minor
  ones are fixed by the author and need no further review.
- A build reviewer must run the full build and test suite itself (the clean-checkout
  sequence in `tools.md`). A reviewer that cannot run commands is not used for
  build review.
- After **2 reviews with major corrections**, stop and give the user three options:
  1. **Another round** with a fresh reviewer (the user may name the model).
  2. **Approve by override.** Log a `- **Approval by user override** (<date>)` entry
     in the Review log with the user's reason. The track then moves on as if the
     review had passed (plan: `approved`; build: Completion report and `built`).
  3. **Reopen** scoping (plan) or the plan itself (build).

  Ask again after each further major round.
- Log every review in the track file's Review log as
  `- **Plan review round N** (<date>). Reviewer: <model>. Verdict: **MAJOR**.` (or
  `Build review round N`, or `NO MAJOR`), followed by the major and minor
  corrections and how they were handled. `tools/review_prompt.py` counts these
  lines to number the next round.

## Context upkeep

- `current_status.md` stays under 150 words. Anything no longer current moves to
  `history.md` as one line plus a link.
- `file_structure.md` stays short.
- `/scope` registers a track in `tracks.md`; `/build` marks it open; `/close_track`
  does the rest. `decisions.md` and `roadmap.md` change only with the user's yes.
- `python tools/check_context.py` must pass.

## Without a human

An agent running a track alone follows the same commands. Wherever a command says
to ask the user, the agent records the question as a blocker in the track file's
Review log and stops. It never guesses a motivation or a decision.
