# /close_track [track]

Finish a built track and fold what it taught back into the project. Default track:
the one with `Status: built`. Confirm each outward step with the user.

## Preconditions

`Status: built`, the build review has no major corrections (or the user approved by
override), the tree is clean.

## Steps

1. **Merge** (ask first). From `main`: `git merge --ff-only track_<stem>`. If `main`
   has moved, rebase the track branch first and re-run the tests. For a worktree,
   remove it afterwards. Delete the merged branch. Never push.
2. **Archive.** `python tools/archive_track.py context/tracks/NN_slug.md --summary
   "<one line>"`. It sets `Status: closed`, moves the file to `archived_tracks/`,
   drops it from `tracks.md` and adds a line to `history.md`.
3. **Update context.**
   - `current_status.md`: rewrite it under 150 words. Move anything no longer
     current to `history.md` as one line plus a link.
   - `file_structure.md`: reflect new or moved files. Keep it short.
   - `roadmap.md`, `decisions.md`, `tech_stack.md`, `tools.md`: show the user the
     proposed change and apply it only on their yes.
4. **Check.** `python tools/check_context.py` must pass.
5. **Reflect on the workflow.** Look at this track's review log and completion
   report. Did scoping miss something a review caught? Did any command or rule
   cause confusion or wasted work? Propose specific edits to `workflow.md` or
   `commands/`, or say there are none. Apply them only on the user's yes, and add a
   line to the track's Completion report noting what changed.
6. **Commit** the context updates on `main` (not pushed).
