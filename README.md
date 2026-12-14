# context-init

A scaffolder that drops a file-based project-management framework, **Context**,
into a repository, so an agent reads the same plan, the same standing decisions
and the same review rules on every run instead of rediscovering them from chat.
One Python script, standard library only, no network access.

The backbone is scope, review plan, build, review build, close track. Humans
drive it with slash commands (`/start`, `/scope`, `/build`, `/close_track`, ...);
an agent can run a track start to finish by following the same command files.

Context was formerly called Conductor. It is not the Gemini CLI `conductor`
extension (`github.com/gemini-cli-extensions/conductor`), which uses a different
layout. If you have that extension installed, agents may read the wrong schema.

## Prerequisites

- `python3`: the only hard requirement.
- `git`: the track lifecycle is branch-per-track.
- Antigravity (`agy`): optional, see below.

## Install

```bash
git clone <this repo> context-init
cd context-init
./install.sh
```

`install.sh` symlinks `context_init` and `agy_headless` into `~/.local/bin`,
then warns if that directory is not on your `PATH`, if `python3` is missing, or
if `agy` is not installed. It never overwrites a real file already sitting at
either name.

## Quickstart

```bash
cd ~/my-project
context_init --name "My Project"
```

That writes `context/`, `tools/archive_track.py`, `tools/check_context.py`,
`.claude/commands/` wrappers, and a `CLAUDE.md` router. Existing files are never
overwritten, so it is safe to re-run.

Then open an agent and tell it to work through section 5 below. `example/` in
this repository is the full output of `context_init --name "Example Project"`.

## Migrating a project from Conductor

There is no migration script. For a small project: rename `conductor/` to
`context/`; rename every file and directory to snake_case (`current-status.md` to
`current_status.md`); delete `AGENTS.md`, `templates/` and `reviews/`; move
old reviews and proposals into `superseded/`; then run `context_init` to fill in
the missing files (commands, tools, `file_structure.md`) and fix links until
`python tools/check_context.py` passes.

## Antigravity and `agy_headless`

`agy_headless` is a non-interactive wrapper around the Antigravity CLI. It takes
a prompt file and a mode and writes the model's response to a file or stdout,
which is what makes Gemini reviews automatable:

```bash
agy_headless --mode=readonly --model gemini-4-carbon-high --prompt-file=plan_review.md  --output=out.md
agy_headless --mode=review   --model gemini-4-carbon-high --prompt-file=build_review.md --output=out.md
```

Modes:

- `--mode=readonly`: inspection only, in the real directory. A safety preamble
  forbids creating, editing or deleting anything, destructive git commands, and
  reading credentials. Use it for plan reviews.
- `--mode=review`: for build reviews, which must run the tests. The wrapper copies
  `--cwd` to a temporary directory (leaving out `node_modules`, `.venv`, build
  output and caches; change this with `--copy-exclude`), rewrites the prompt's paths
  to the copy, and runs the agent there. The agent may install dependencies from
  the lockfile, build, test and make probe edits. The copy is then deleted
  (`--keep-copy` keeps it). The real tree is never the working directory, and the
  wrapper compares `git status`, HEAD and refs of the real repository (and of git
  repositories nested up to two levels down) before and after, warning on any
  change.
- `--mode=edit`: implementation, in the real directory.

`--timeout` (default 3600 s; exit code 3) kills a stuck run. `--heartbeat`
(default 60 s) prints "still running" to stderr, because agy writes its answer
only at the end. Model ids come from `agy models`; the model lists in
`context/workflow.md` use them. Without `agy` on your `PATH` the framework still
works: run Claude reviews as subagents, or run the review prompts by hand.
`tools/review_prompt.py` writes the prompts for either.

## Regenerating the docs

`context_init` is the single source of truth. `README.md` and `example/` are
generated from it:

```bash
make regen    # rewrite README.md and example/ from the script
make check    # fail if either is stale
```

Edit `README.head.md` for this preamble, or the template constants inside
`context_init` for anything below the line. Never edit `README.md` directly.

---

# Context: File-Based Project Management for Agentic Software Engineering

Context keeps the plan, the standing decisions and the review rules in the
repository, so an agent reads the same things on every run instead of
rediscovering them from chat. The backbone is:

    scope -> review plan -> build -> review build -> close track

Effort goes up front (scoping and plan review) so that building is routine.

---

## 1. Layout

Everything lives in `context/`. `CLAUDE.md` at the repository root points at
`context/index.md`, which lists the required reading.

Required reading (every agent, every task):
- `project.md`: mission, safety invariants, non-goals.
- `current_status.md`: what works right now. Under 150 words; anything no
  longer current moves to `history.md` as one line plus a link.
- `file_structure.md`: short map of where things live.
- `tracks.md`: which tracks are open or proposed.
- `workflow.md`: model tiers, lifecycle, review rules.
- The open track's file, in full.

On demand: `decisions.md`, `tech_stack.md`, `tools.md`, `roadmap.md`.
Deep storage (never loaded by default): `history.md`, `archived_tracks/`,
`deferred/`, `reference/`, `superseded/`.

Every name is snake_case. There is one document per track
(`tracks/NN_slug.md`): the plan, the review log and the completion report all
live in it.

---

## 2. Commands

Each command is plain markdown in `context/commands/<name>.md`, so any agent
(or a human pasting the file) behaves the same. `.claude/commands/` holds thin
wrappers so Claude Code offers them as slash commands.

- `/start`: read the required reading, then give a one-sentence summary and up
  to three recommended next steps. Writes nothing.
- `/scope <topic>`: clarify the task, run the pre-scope adjacency check,
  outline an approach, question the user until the motivation and approach are
  settled, write the plan, then run `/review_plan` until it passes.
- `/review_plan [track]`: a fresh reviewer checks the plan; repeat until a
  review has no major corrections.
- `/build [track]`: implement the approved plan on a track branch, then run
  `/review_build`, then write the completion report.
- `/review_build [track]`: a fresh reviewer checks the diff against the plan and
  runs the full build and test suite itself.
- `/close_track [track]`: merge, update the context files, archive the track,
  and consider whether the track suggests improvements to the workflow.

`tools/review_prompt.py plan|build <track file>` writes a reviewer's prompt from
the command files and numbers the round from the track's Review log.

---

## 3. Model tiers and reviews

`workflow.md` lists the model tiers (mini, standard, large) and which tier does
which step, by the track's complexity (Low, Medium, High, xHigh). All models run
at high effort. A review is major if the plan or build fails to trace back to
its motivation, takes the wrong approach, ignores relevant existing code, or is
ambiguous enough that two builders would diverge. Reviews repeat until one has
no major corrections. After two reviews with major corrections, the user chooses:
another round, approval by override (logged in the track's Review log with the
reason), or reopening scoping (plan) or the plan (build).

Build reviewers must run the build and tests themselves. Gemini plan reviews use
`agy_headless --mode=readonly`; Gemini build reviews use `agy_headless
--mode=review`, which runs the agent in a disposable copy of the project.

Track files can open with an optional "Verify assumptions" phase: a table of the
facts about outside platforms, libraries or APIs that later phases rely on, checked
against docs or experiments before any code depends on them.

---

## 4. CLI usage: `context_init`

```bash
context_init --name "My Project"                  # in the project root
context_init --name "My Project" --target-dir DIR # or somewhere else
context_init --name "My Project" --source-repo product  # private context, separate source repo
```

Existing files are never overwritten, so it is safe to re-run.

Options:
- `-h, --help`: print this README.
- `--help-short`: concise flag syntax.
- `--name NAME`: project name (default "My Project").
- `--target-dir PATH`: directory to initialise (default: current directory).
- `--source-repo DIR`: two-repo layout. The target becomes a private context repo,
  and the product lives in its own git repo at `DIR` (inside the target, ignored by
  the context repo, possibly public). The Git rules, `/build` and `/close_track`
  change to match:
  - source-repo code, comments and commit messages never mention tracks, reviews
    or context files;
  - the source repo uses a repo-local git identity set by the user;
  - `/close_track` offers to squash the track into one product-focused commit.

---

## 5. Agent post-initialisation checklist

An agent that has just run `context_init` must:

1. Write `context/project.md` (mission, safety invariants, non-goals) and
   decision 1 in `context/decisions.md` (the failure the project must never allow).
2. Fill in `context/tech_stack.md` and the test command in `context/tools.md`.
3. Sequence milestones in `context/roadmap.md`.
4. Run `python tools/check_context.py`. It warns about every unfilled stub.
5. With `--source-repo`: ask the user to run `git -C <DIR> init` and set a
   repo-local identity there (for a public repo, the project account's noreply
   address) before its first commit.
6. Run `/scope` for track 01.

