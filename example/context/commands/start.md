# /start

Orient a human or agent at the start of a session. Read-only.

1. Read `context/index.md`, then every file in its Required Reading list, in full
   (including the open track's file, if one is open).
2. Run `git status -sb`, and `python tools/check_context.py` if it exists.
3. Reply with exactly:
   - One sentence: what the project is and where it stands.
   - Up to three bullets of recommended next steps, each naming the command to run.
   - Only if something is wrong, one line starting `Drift:` (check_context
     findings, a dirty tree, a branch that contradicts `tracks.md`).

Write nothing. Stop after the reply.
