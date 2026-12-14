#!/usr/bin/env python3
"""review_prompt.py - write a fresh reviewer's prompt for /review_plan or /review_build.

    python tools/review_prompt.py plan  context/tracks/NN_slug.md [--out FILE]
    python tools/review_prompt.py build context/tracks/NN_slug.md [--out FILE]

The round number comes from the track's Review log (lines like
`- **Plan review round 2** ...`), so it is never copied by hand. The reviewer's
instructions are the "## Reviewer" section of context/commands/review_<kind>.md.
"""
import argparse, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_REPO = ""  # set by context_init --source-repo; empty for one repo


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def next_round(track_text, kind):
    label = "Plan" if kind == "plan" else "Build"
    rounds = [int(n) for n in re.findall(rf"\*\*{label} review round (\d+)\*\*", track_text)]
    return max(rounds, default=0) + 1


def main():
    ap = argparse.ArgumentParser(description="Write a reviewer prompt.")
    ap.add_argument("kind", choices=["plan", "build"])
    ap.add_argument("track_file", help="context/tracks/NN_slug.md")
    ap.add_argument("--round", type=int, help="Override the round number")
    ap.add_argument("--note", default="", help="Extra context from the author, appended verbatim")
    ap.add_argument("--out", help="Write here instead of stdout")
    args = ap.parse_args()

    track = os.path.abspath(args.track_file)
    if not os.path.isfile(track):
        sys.exit(f"Error: track file not found: {track}")
    with open(track, encoding="utf-8") as f:
        track_text = f.read()
    cmd_path = os.path.join(ROOT, "context", "commands", f"review_{args.kind}.md")
    with open(cmd_path, encoding="utf-8") as f:
        reviewer = section(f.read(), "Reviewer")
    git = f"git -C {SOURCE_REPO}" if SOURCE_REPO else "git"
    reviewer = reviewer.replace("{git}", git)
    rnd = args.round or next_round(track_text, args.kind)
    rel_track = os.path.relpath(track, ROOT)
    what = "plan" if args.kind == "plan" else "build"
    no_context = "scoping" if args.kind == "plan" else "build"

    lines = [
        f"You are a fresh {what} reviewer for the project at {ROOT}. You have no {no_context} context.",
        f"This is {what} review round {rnd}.",
    ]
    if rnd > 1:
        lines.append(f"Earlier rounds are in the track file's Review log. Review the {what} as it now "
                     "stands, independently; do not just re-check earlier items.")
    lines += [
        "",
        f"Paths below are relative to {ROOT}.",
        "",
        "## Read first, in full",
        "1. CLAUDE.md, context/index.md and every file in its Required reading list. "
        "context/workflow.md defines Major and Minor corrections; use those definitions exactly.",
        f"2. {rel_track}: the track under review, including every `Deviation:` line and the Review log.",
        "3. context/decisions.md, context/tech_stack.md and context/tools.md.",
    ]
    if args.kind == "build":
        lines.append(f"4. The whole change: `{git} diff main...HEAD` and `{git} log main..HEAD`. "
                     "Read the changed files in full, not only the hunks.")
    lines += ["", f"## Your instructions (from context/commands/review_{args.kind}.md)", "", reviewer, "", "## Rules"]
    if args.kind == "plan":
        lines.append("Do not create, edit or delete any file, and do not change git state.")
    else:
        lines.append("Do not change tracked files or git state (no commit, checkout, reset, stash, branch). "
                     "Run the full clean-checkout sequence in context/tools.md (it writes only ignored "
                     "build output) and report the results. Probe edits belong in a scratch copy, never "
                     "in the project.")
    if args.note:
        lines += ["", "## Note from the author", args.note]
    lines += [
        "",
        "## Output format (exactly; this is your entire answer)",
        "### Major corrections",
        "Numbered. Each with location, the problem, why it is Major per workflow.md, and the concrete fix. \"None.\" if none.",
        "### Minor corrections",
        "Numbered, each with a concrete fix. \"None.\" if none.",
    ]
    if args.kind == "build":
        lines += ["### Test run", "The commands you ran and their pass/fail summary, with counts."]
    lines += ["### Verdict", "Exactly `NO MAJOR` or `MAJOR`.", ""]

    prompt = "\n".join(lines)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(prompt)
        print(f"{what} review round {rnd} prompt -> {args.out}")
    else:
        sys.stdout.write(prompt)


if __name__ == "__main__":
    main()
