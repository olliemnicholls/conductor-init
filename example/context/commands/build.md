# /build [track]

Implement an approved plan. Default track: the one with `Status: approved`. Tier:
see `workflow.md` (mini for Low, standard otherwise).

## Preconditions

- `Status: approved`.
- `git status` is clean. If it is not, stop and tell the user. Do not stash for them.
- On `main`, or the branch the track will merge into.

## Steps

1. Create the branch: `git switch -c track_<file stem>`. If other work is in
   progress, use a worktree: `git worktree add ../<repo>_<stem> -b track_<stem>`.
2. Set `Status: building`, move the track to **Open** in `tracks.md` (`[x]`), commit.
3. For each phase, in order:
   - Do exactly what the steps say. Write the tests the phase's `Verify:` names; run
     them with the command in `tools.md`.
   - If you must deviate, add one `Deviation:` line to the phase explaining why. If
     the deviation changes the plan's intent, stop and ask (record it as a blocker if
     unattended).
   - Commit at the end of the phase. Never push.
4. When all phases are done, run the full test suite.
5. Run `/review_build`. Repeat until a review has no major corrections.
6. Write the Completion report in the track file: what shipped, deviations,
   follow-ups, and test results. Set `Status: built` and commit.
7. Tell the user to run `/close_track`.
